namespace Dojo;

/// <summary>The rules of short links, with the links in memory.</summary>
public sealed class Shortener
{
    /// <summary>Stores a new link, with a random code when none is given.</summary>
    public Link Create(NewLink request) =>
        throw new NotImplementedException("TODO: check the url and the code, and store the link");

    /// <summary>Counts one click and returns the target url.</summary>
    public string Follow(string code) =>
        throw new NotImplementedException("TODO: count the click without losing any");

    public Link Find(string code) => throw new NotImplementedException("TODO: the link, or NotFound");

    /// <summary>The most clicked links first; ties by code.</summary>
    public IReadOnlyList<Link> Top(int limit) => throw new NotImplementedException("TODO: sort the links");
}
