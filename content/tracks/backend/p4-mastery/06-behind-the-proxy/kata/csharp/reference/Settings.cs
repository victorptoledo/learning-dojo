using System.Globalization;
using System.Net;
using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>The configuration of the service, read once from the environment.</summary>
public sealed partial record Settings(
    int Port, string DatabaseUrl, string LogLevel, IReadOnlyList<IPNetwork> TrustedProxies, TimeSpan ShutdownGrace)
{
    private static readonly string[] Levels = ["DEBUG", "INFO", "WARN", "ERROR"];

    /// <summary>The settings, or one ConfigException with every problem.</summary>
    public static Settings FromEnv(IReadOnlyDictionary<string, string> env)
    {
        List<string> problems = [];
        var port = Number("PORT", 8080, 1, 65535);
        var databaseUrl = Read("DATABASE_URL");
        if (databaseUrl.Length == 0)
        {
            problems.Add("DATABASE_URL is required");
        }
        else if (!databaseUrl.StartsWith("postgres://", StringComparison.Ordinal)
            && !databaseUrl.StartsWith("postgresql://", StringComparison.Ordinal))
        {
            problems.Add("DATABASE_URL must be a postgres:// or postgresql:// URL");
        }

        var level = Read("LOG_LEVEL") is { Length: > 0 } given ? given : "INFO";
        if (!Levels.Contains(level.ToUpperInvariant()))
        {
            problems.Add($"LOG_LEVEL must be one of {string.Join(", ", Levels)}, got \"{level}\"");
        }

        List<IPNetwork> proxies = [];
        foreach (var entry in Forwarding.Values(Read("TRUSTED_PROXIES")))
        {
            try
            {
                proxies.Add(Networks.Parse(entry));
            }
            catch (FormatException)
            {
                problems.Add($"TRUSTED_PROXIES has an invalid entry \"{entry}\"");
            }
        }

        var grace = Number("SHUTDOWN_GRACE_SECONDS", 20, 0, 300);
        return problems.Count > 0
            ? throw new ConfigException(problems)
            : new Settings(port, databaseUrl, level.ToUpperInvariant(), proxies, TimeSpan.FromSeconds(grace));

        string Read(string name) => env.GetValueOrDefault(name, "").Trim();

        int Number(string name, int fallback, int min, int max)
        {
            var text = Read(name);
            if (text.Length == 0)
            {
                return fallback;
            }

            if (!int.TryParse(text, NumberStyles.None, CultureInfo.InvariantCulture, out var number)
                || number < min || number > max)
            {
                problems.Add($"{name} must be a number from {min} to {max}, got \"{text}\"");
            }

            return number;
        }
    }

    /// <summary>Without the database password, so that it is safe to log.</summary>
    public override string ToString() =>
        $"Settings {{ Port = {Port}, DatabaseUrl = {Password.Replace(DatabaseUrl, "$1***@")}, LogLevel = {LogLevel} }}";

    /// <summary>[^/]* is greedy: it goes on to the last @ before the path.</summary>
    [GeneratedRegex("(://[^:/@]*:)[^/]*@")]
    private static partial Regex Password { get; }
}
