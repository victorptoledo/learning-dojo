namespace Dojo;

/// <summary>What can go wrong with a link, and the status of its answer.</summary>
public sealed class LinkException : Exception
{
    private LinkException(int status, string message)
        : base(message) => Status = status;

    public int Status { get; }

    public static LinkException InvalidUrl(string? url) => new(400, $"not an http(s) url: {url}");

    public static LinkException InvalidCode(string code) =>
        new(400, $"codes are 3 to 20 letters, digits or dashes: {code}");

    public static LinkException CodeTaken(string code) => new(409, $"code {code} is taken");

    public static LinkException NotFound(string code) => new(404, $"no link {code}");
}
