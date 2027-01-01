using System.Net;

namespace Dojo;

/// <summary>Who sent a request that may have come through reverse proxies.</summary>
public static class Forwarding
{
    /// <summary>The client, believing the X-Forwarded headers only when they come from a trusted proxy.</summary>
    public static ClientInfo Resolve(
        string remoteAddr, IEnumerable<KeyValuePair<string, string>> headers, IReadOnlyList<IPNetwork> trusted)
    {
        var values = headers
            .SelectMany(header => Values(header.Value), (header, value) => (header.Key, Value: value))
            .ToLookup(pair => pair.Key, pair => pair.Value, StringComparer.OrdinalIgnoreCase);
        var host = values["Host"].LastOrDefault();
        if (!Networks.Contain(trusted, remoteAddr))
        {
            return new ClientInfo(remoteAddr, "http", host);
        }

        List<string> chain = [.. values["X-Forwarded-For"], remoteAddr];
        var client = chain.FindLast(ip => !Networks.Contain(trusted, ip)) ?? chain[0];
        var isHttps = string.Equals(
            values["X-Forwarded-Proto"].LastOrDefault(), "https", StringComparison.OrdinalIgnoreCase);
        return new ClientInfo(client, isHttps ? "https" : "http", values["X-Forwarded-Host"].LastOrDefault() ?? host);
        // ... then walk X-Forwarded-For plus remoteAddr from the right
    }

    /// <summary>The comma-separated values, trimmed, without the empty ones.</summary>
    internal static string[] Values(string text) =>
        text.Split(',', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries);
}
