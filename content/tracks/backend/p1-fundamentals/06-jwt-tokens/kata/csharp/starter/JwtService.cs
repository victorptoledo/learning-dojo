namespace Dojo;

/// <summary>Issues and verifies HS256 JSON Web Tokens.</summary>
public sealed class JwtService(byte[] secret, TimeProvider clock)
{
    private readonly byte[] secret = secret;
    private readonly TimeProvider clock = clock;

    public string Issue(string subject, IReadOnlyList<string> roles, TimeSpan lifetime) =>
        throw new NotImplementedException("TODO: base64url(header).base64url(payload).base64url(signature)");

    public Claims Verify(string? token) =>
        throw new NotImplementedException("TODO: check the token in the order of the README");
}
