namespace Dojo;

/// <summary>One cache server. Every method may throw <see cref="ShardUnavailableException"/>.</summary>
public interface IShard
{
    void Put(string key, string value);

    string? Get(string key);

    /// <summary>The health check: true when the shard can serve again.</summary>
    bool Ping();
}

/// <summary>Thrown by a shard that cannot serve (a timeout, a refused connection).</summary>
public class ShardUnavailableException(string message) : Exception(message);

/// <summary>Thrown by the client when no replica of a key accepted a write.</summary>
public class UnavailableException(string message) : Exception(message);
