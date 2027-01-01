using System.Buffers.Text;
using System.Security.Cryptography;
using System.Text.Json.Nodes;
using System.Text.Json;
using System.Text;
using Xunit;

namespace Dojo.Tests;

public class JwtGradingTest
{
    private static readonly DateTimeOffset Now = new(2026, 11, 14, 10, 0, 0, TimeSpan.Zero);
    private static readonly TimeSpan Quarter = TimeSpan.FromMinutes(15);

    private static byte[] Bytes(string text) => Encoding.UTF8.GetBytes(text);

    private static readonly byte[] Secret = Bytes("dojo-test-secret-with-at-least-32-bytes!");

    private sealed class FixedClock(DateTimeOffset now) : TimeProvider
    {
        public override DateTimeOffset GetUtcNow() => now;
    }

    private static JwtService At(DateTimeOffset moment) => new(Secret, new FixedClock(moment));

    private static string Encode(string text) => Base64Url.EncodeToString(Bytes(text));

    private static string Decode(string part) => Encoding.UTF8.GetString(Base64Url.DecodeFromChars(part));

    /// <summary>A token with a correct signature, whatever it says.</summary>
    private static string Signed(string header, string payload)
    {
        var text = $"{Encode(header)}.{Encode(payload)}";
        return $"{text}.{Base64Url.EncodeToString(HMACSHA256.HashData(Secret, Bytes(text)))}";
    }

    private static string Reason(JwtService service, string? token) =>
        Assert.Throws<InvalidTokenException>(() => service.Verify(token)).Reason;

    [Fact]
    public void ATokenHasThreeBase64UrlPartsWithTheStandardHeader()
    {
        var parts = At(Now).Issue("ada", ["USER"], Quarter).Split('.');
        Assert.Equal(3, parts.Length);
        var header = JsonSerializer.Deserialize<Dictionary<string, string>>(Decode(parts[0]));
        Assert.Equal(new Dictionary<string, string> { ["alg"] = "HS256", ["typ"] = "JWT" }, header);
        Assert.All(parts, part => Assert.Matches(@"^[A-Za-z0-9_-]+$", part));
    }

    [Fact]
    public void ThePayloadIsReadableByAnyone()
    {
        var payload = Decode(At(Now).Issue("ada", ["USER", "ADMIN"], Quarter).Split('.')[1]);
        var expected = $$"""{"sub": "ada", "exp": {{Now.ToUnixTimeSeconds() + 900}}, "roles": ["USER", "ADMIN"]}""";
        Assert.True(JsonNode.DeepEquals(JsonNode.Parse(expected), JsonNode.Parse(payload)), payload);
    }

    [Fact]
    public void TheSignatureIsHmacSha256OfHeaderDotPayload()
    {
        var token = At(Now).Issue("ada", [], TimeSpan.FromMinutes(1));
        var dot = token.LastIndexOf('.');
        Assert.Equal(HMACSHA256.HashData(Secret, Bytes(token[..dot])), Base64Url.DecodeFromChars(token[(dot + 1)..]));
    }

    [Fact]
    public void AValidTokenGivesBackItsClaims()
    {
        var token = At(Now).Issue("linus", ["USER"], Quarter);
        var claims = At(Now.AddMinutes(1)).Verify(token);
        Assert.Equal(("linus", Now + Quarter), (claims.Subject, claims.ExpiresAt));
        Assert.Equal(["USER"], claims.Roles);
    }

    [Fact]
    public void ATokenWithoutRolesHasNone()
    {
        var token = Signed("""{"alg": "HS256"}""", $$"""{"sub": "ada", "exp": {{Now.ToUnixTimeSeconds() + 60}}}""");
        Assert.Empty(At(Now).Verify(token).Roles);
    }

    [Fact]
    public void AnExpiredTokenIsRefused()
    {
        var token = At(Now).Issue("ada", [], Quarter);
        Assert.Equal("expired", Reason(At(Now + Quarter), token));
        Assert.Equal("expired", Reason(At(Now.AddHours(1)), token));
        At(Now.AddSeconds(899)).Verify(token);
    }

    [Fact]
    public void ATamperedPayloadIsRefused()
    {
        var parts = At(Now).Issue("ada", ["USER"], Quarter).Split('.');
        var forged = Encode($$"""{"sub": "ada", "exp": {{Now.ToUnixTimeSeconds() + 900}}, "roles": ["ADMIN"]}""");
        Assert.Equal("bad signature", Reason(At(Now), $"{parts[0]}.{forged}.{parts[2]}"));
    }

    [Fact]
    public void AMissingOrShortSignatureIsRefused()
    {
        var token = At(Now).Issue("ada", ["USER"], Quarter);
        var dot = token.LastIndexOf('.');
        Assert.Equal("bad signature", Reason(At(Now), token[..(dot + 1)]));
        Assert.Equal("bad signature", Reason(At(Now), token[..(dot + 21)]));
    }

    [Fact]
    public void ATokenSignedWithAnotherKeyIsRefused()
    {
        var other = new JwtService(Bytes("another-secret-that-is-also-long-enough"), new FixedClock(Now));
        Assert.Equal("bad signature", Reason(At(Now), other.Issue("ada", [], Quarter)));
    }

    [Fact]
    public void TheNoneAlgorithmIsRefused()
    {
        var payload = $$"""{"sub": "root", "exp": {{Now.ToUnixTimeSeconds() + 600}}}""";
        var unsigned = $"{Encode("""{"alg": "none", "typ": "JWT"}""")}.{Encode(payload)}.";
        Assert.Equal("unsupported algorithm", Reason(At(Now), unsigned));
        Assert.Equal("unsupported algorithm", Reason(At(Now), Signed("""{"alg": "HS512"}""", payload)));
    }

    [Theory]
    [InlineData("not-a-token")]
    [InlineData("a.b")]
    [InlineData("a.b.c.d")]
    [InlineData("!!!.???.***")]
    [InlineData("W10.e30.x")]
    [InlineData("")]
    [InlineData(null)]
    public void MalformedTokensAreRefused(string? token) => Assert.Equal("malformed", Reason(At(Now), token));

    [Theory]
    [InlineData("""{"sub": "ada"}""")]
    [InlineData("""{"exp": 1999999999}""")]
    [InlineData("[]")]
    [InlineData("not json")]
    public void SignedTokensWithoutSubOrExpAreMalformed(string payload) =>
        Assert.Equal("malformed", Reason(At(Now), Signed("""{"alg": "HS256"}""", payload)));
}
