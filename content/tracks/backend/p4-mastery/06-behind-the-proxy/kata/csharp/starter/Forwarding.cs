using System.Net;

namespace Dojo;

/// <summary>Who sent a request that may have come through reverse proxies.</summary>
public static class Forwarding
{
    /// <summary>The client, believing the X-Forwarded headers only when they come from a trusted proxy.</summary>
    public static ClientInfo Resolve(
        string remoteAddr, IEnumerable<KeyValuePair<string, string>> headers, IReadOnlyList<IPNetwork> trusted) =>
        throw new NotImplementedException("todo find the client");
}
