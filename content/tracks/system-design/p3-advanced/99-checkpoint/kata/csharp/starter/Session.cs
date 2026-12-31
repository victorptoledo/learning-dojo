namespace Dojo;

/// <summary>What a session has seen of one partition: the epoch it saw it in and the log position.</summary>
public sealed record Token(int Epoch, int Position);

/// <summary>A client's session: one token per partition it has written to or read from.</summary>
public sealed class Session
{
    private readonly Dictionary<int, Token> tokens = [];

    /// <summary>The token of a partition, or null if the session has not touched it yet.</summary>
    public Token? Token(int partition) => tokens.GetValueOrDefault(partition);

    /// <summary>Replaces the token of a partition. The store decides what the new token is.</summary>
    public void Advance(int partition, Token token) => tokens[partition] = token;
}
