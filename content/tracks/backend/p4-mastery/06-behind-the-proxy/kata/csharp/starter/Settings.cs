using System.Net;

namespace Dojo;

/// <summary>The configuration of the service, read once from the environment.</summary>
public sealed record Settings(
    int Port, string DatabaseUrl, string LogLevel, IReadOnlyList<IPNetwork> TrustedProxies, TimeSpan ShutdownGrace)
{
    // TODO: ToString() must not show the database password.

    /// <summary>The settings, or one ConfigException with every problem.</summary>
    public static Settings FromEnv(IReadOnlyDictionary<string, string> env) =>
        throw new NotImplementedException("todo read and check every variable");
}
