using System.Security.Cryptography;
using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>The rules of short links, with the links in memory.</summary>
public sealed class Shortener
{
    private const string Alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";

    private readonly Lock gate = new();
    private readonly Dictionary<string, Link> links = [];

    /// <summary>Stores a new link, with a random code when none is given.</summary>
    public Link Create(NewLink request)
    {
        var url = ValidUrl(request.Url);
        lock (gate)
        {
            var code = request.Code?.Trim() ?? FreeCode();
            if (!Regex.IsMatch(code, @"\A[A-Za-z0-9-]{3,20}\z"))
            {
                throw LinkException.InvalidCode(code);
            }

            var link = new Link(code, url, 0);
            return links.TryAdd(code, link) ? link : throw LinkException.CodeTaken(code);
        }
    }

    /// <summary>Counts one click and returns the target url.</summary>
    public string Follow(string code)
    {
        lock (gate)
        {
            var link = Find(code);
            links[code] = link with { Clicks = link.Clicks + 1 };
            return link.Url;
        }
    }

    public Link Find(string code)
    {
        lock (gate)
        {
            return links.GetValueOrDefault(code) ?? throw LinkException.NotFound(code);
        }
    }

    /// <summary>The most clicked links first; ties by code.</summary>
    public IReadOnlyList<Link> Top(int limit)
    {
        lock (gate)
        {
            return
            [
                .. links.Values
                    .OrderByDescending(link => link.Clicks)
                    .ThenBy(link => link.Code, StringComparer.Ordinal)
                    .Take(limit),
            ];
        }
    }

    private string FreeCode()
    {
        while (true)
        {
            var code = RandomNumberGenerator.GetString(Alphabet, 7);
            if (!links.ContainsKey(code))
            {
                return code;
            }
        }
    }

    private static string ValidUrl(string? text) =>
        Uri.TryCreate(text?.Trim(), UriKind.Absolute, out var uri)
        && (uri.Scheme == Uri.UriSchemeHttp || uri.Scheme == Uri.UriSchemeHttps)
            ? uri.AbsoluteUri
            : throw LinkException.InvalidUrl(text);
}
