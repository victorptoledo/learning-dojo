namespace Dojo;

/// <summary>
/// Why a token was refused: "malformed", "unsupported algorithm", "bad signature" or "expired".
/// </summary>
public sealed class InvalidTokenException(string reason) : Exception(reason)
{
    public string Reason => Message;
}
