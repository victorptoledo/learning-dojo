namespace Dojo.Tests;

/// <summary>An in-memory shard the tests can break and repair, counting the calls it gets.</summary>
internal sealed class MemoryShard : IShard
{
    public Dictionary<string, string> Data { get; } = [];
    public bool Failing { get; set; }
    public bool AnswersPing { get; set; } = true;
    public int Puts { get; private set; }
    public int Gets { get; private set; }
    public int Pings { get; private set; }

    public void Put(string key, string value)
    {
        Puts++;
        ThrowIfFailing();
        Data[key] = value;
    }

    public string? Get(string key)
    {
        Gets++;
        ThrowIfFailing();
        return Data.GetValueOrDefault(key);
    }

    public bool Ping()
    {
        Pings++;
        return AnswersPing && !Failing;
    }

    private void ThrowIfFailing()
    {
        if (Failing) throw new ShardUnavailableException("down");
    }
}
