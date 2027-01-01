using System.Buffers.Text;
using System.Security.Cryptography;
using System.Text.Json;
using System.Text;

namespace Dojo;

/// <summary>Issues and verifies HS256 JSON Web Tokens.</summary>
public sealed class JwtService(byte[] secret, TimeProvider clock)
{
    private static readonly JsonSerializerOptions CamelCase = new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase };

    public string Issue(string subject, IReadOnlyList<string> roles, TimeSpan lifetime)
    {
        var expires = (clock.GetUtcNow() + lifetime).ToUnixTimeSeconds();
        var signed = $"{Encode(new Header("HS256", "JWT"))}.{Encode(new Payload(subject, expires, roles))}";
        return $"{signed}.{Base64Url.EncodeToString(Sign(signed))}";
    }

    public Claims Verify(string? token)
    {
        if (token?.Split('.') is not [var header, var payload, var signature])
        {
            throw new InvalidTokenException("malformed");
        }

        if (Decode<Header>(header).Alg != "HS256")
        {
            throw new InvalidTokenException("unsupported algorithm");
        }

        if (!CryptographicOperations.FixedTimeEquals(Sign($"{header}.{payload}"), Decode(signature)))
        {
            throw new InvalidTokenException("bad signature");
        }

        if (Decode<Payload>(payload) is not { Sub: { } subject, Exp: { } expires, Roles: var roles })
        {
            throw new InvalidTokenException("malformed");
        }

        var expiresAt = DateTimeOffset.FromUnixTimeSeconds(expires);
        return clock.GetUtcNow() < expiresAt
            ? new Claims(subject, expiresAt, roles ?? [])
            : throw new InvalidTokenException("expired");
    }

    private byte[] Sign(string text) => HMACSHA256.HashData(secret, Encoding.UTF8.GetBytes(text));

    private static string Encode<T>(T value) =>
        Base64Url.EncodeToString(JsonSerializer.SerializeToUtf8Bytes(value, CamelCase));

    private static byte[] Decode(string part)
    {
        try
        {
            return Base64Url.DecodeFromChars(part);
        }
        catch (FormatException)
        {
            throw new InvalidTokenException("malformed");
        }
    }

    private static T Decode<T>(string part)
    {
        try
        {
            return JsonSerializer.Deserialize<T>(Decode(part), CamelCase)
                ?? throw new InvalidTokenException("malformed");
        }
        catch (JsonException)
        {
            throw new InvalidTokenException("malformed");
        }
    }

    private sealed record Header(string? Alg, string? Typ);

    private sealed record Payload(string? Sub, long? Exp, IReadOnlyList<string>? Roles);
}
