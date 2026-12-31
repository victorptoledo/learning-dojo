namespace Dojo;

/// <summary>Storage that rejects writes from holders whose token has been superseded.</summary>
public sealed class FencedStore
{
    /// <summary>The highest token seen (0 before any write).</summary>
    public long HighestToken => throw new NotImplementedException("todo highest token");

    public void Write(string key, string value, long token)
    {
        throw new NotImplementedException("todo write");
    }

    public string? Read(string key)
    {
        throw new NotImplementedException("todo read");
    }
}
