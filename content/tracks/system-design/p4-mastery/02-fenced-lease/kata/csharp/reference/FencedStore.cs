namespace Dojo;

/// <summary>Storage that rejects writes from holders whose token has been superseded.</summary>
public sealed class FencedStore
{
    private readonly Lock gate = new();
    private readonly Dictionary<string, string> data = [];
    private long highest;

    /// <summary>The highest token seen (0 before any write).</summary>
    public long HighestToken
    {
        get
        {
            lock (gate)
            {
                return highest;
            }
        }
    }

    public void Write(string key, string value, long token)
    {
        lock (gate)
        {
            if (token < highest)
            {
                throw new StaleTokenException(token, highest);
            }
            highest = token;
            data[key] = value;
        }
    }

    public string? Read(string key)
    {
        lock (gate)
        {
            return data.GetValueOrDefault(key);
        }
    }
}
