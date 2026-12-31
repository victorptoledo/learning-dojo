using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>An in-memory articles API that answers with the right status codes; see the README.</summary>
public sealed partial class ArticlesApi
{
    private static readonly Method[] CollectionMethods = [Method.Get, Method.Head, Method.Post, Method.Options];

    private static readonly Method[] ItemMethods =
        [Method.Get, Method.Head, Method.Put, Method.Patch, Method.Delete, Method.Options];

    private readonly SortedDictionary<long, Article> articles = [];
    private long nextId = 1;

    /// <summary>Stores an article directly, as version 1, for tests and seed data.</summary>
    public void Seed(long id, string title)
    {
        Store(id, new Article(title, 1));
    }

    public Response Handle(Request request)
    {
        var item = ItemPath().Match(request.Path);
        if (!item.Success && request.Path != "/articles")
        {
            return new Response(404);
        }

        if (request.Token is not ("reader" or "writer"))
        {
            return new Response(401, "", ("WWW-Authenticate", "Bearer"));
        }

        var methods = item.Success ? ItemMethods : CollectionMethods;
        var allow = ("Allow", string.Join(", ", methods).ToUpperInvariant());
        if (!methods.Contains(request.Method))
        {
            return new Response(405, "", allow);
        }

        if (request.Method == Method.Options)
        {
            return new Response(204, "", allow);
        }

        if (!Methods.IsSafe(request.Method) && request.Token != "writer")
        {
            return new Response(403);
        }

        if (item.Success)
        {
            return Item(request, long.Parse(item.Groups[1].ValueSpan));
        }

        return request.Method switch
        {
            Method.Post => Write(nextId, request.Body),
            Method.Head => new Response(200),
            _ => new Response(200, string.Join(",", articles.Keys)),
        };
    }

    private Response Item(Request request, long id)
    {
        var article = articles.GetValueOrDefault(id);
        if (article is null && request.Method != Method.Put)
        {
            return new Response(404);
        }

        if (request.IfMatch is not null && request.IfMatch != article?.ETag)
        {
            return new Response(412);
        }

        switch (request.Method)
        {
            case Method.Get when article is not null:
                return new Response(200, article.Title, ("ETag", article.ETag));
            case Method.Head when article is not null:
                return new Response(200, "", ("ETag", article.ETag));
            case Method.Delete:
                articles.Remove(id);
                return new Response(204);
            default:
                return Write(id, request.Body);
        }
    }

    /// <summary>Creates or replaces an article: 201 or 200.</summary>
    private Response Write(long id, string? body)
    {
        var title = (body ?? "").Trim();
        if (title.Length is 0 or > 80)
        {
            return new Response(422);
        }

        if (articles.Any(other => other.Key != id && other.Value.Title.Equals(title, StringComparison.OrdinalIgnoreCase)))
        {
            return new Response(409);
        }

        var old = articles.GetValueOrDefault(id);
        var article = new Article(title, (old?.Version ?? 0) + 1);
        Store(id, article);
        return old is null
            ? new Response(201, title, ("Location", $"/articles/{id}"), ("ETag", article.ETag))
            : new Response(200, title, ("ETag", article.ETag));
    }

    private void Store(long id, Article article)
    {
        articles[id] = article;
        nextId = Math.Max(nextId, id + 1);
    }

    [GeneratedRegex("^/articles/([1-9][0-9]{0,17})$")]
    private static partial Regex ItemPath();

    private sealed record Article(string Title, int Version)
    {
        public string ETag => $"\"v{Version}\"";
    }
}
