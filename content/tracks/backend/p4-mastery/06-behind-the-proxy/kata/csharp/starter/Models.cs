namespace Dojo;

/// <summary>Who really sent a request: the client's address, the scheme it used and the host it asked for.</summary>
public sealed record ClientInfo(string Ip, string Scheme, string? Host);

/// <summary>Every configuration problem, so one restart fixes them all.</summary>
public sealed class ConfigException(IReadOnlyList<string> problems) : Exception(string.Join("; ", problems))
{
    public IReadOnlyList<string> Problems { get; } = problems;
}
