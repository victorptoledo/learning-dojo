using System.Collections.Concurrent;

namespace Dojo;

/// <summary>Two articles to start with, kept in memory. Written for you.</summary>
public sealed class ArticleStore
{
    private readonly ConcurrentDictionary<long, Article> articles = new()
    {
        [1] = new Article(1, "Hello, HTTP", "Methods, status codes and headers.", 1),
        [2] = new Article(2, "Caching", "ETag and Cache-Control.", 1),
    };

    public Article? Find(long id) => articles.GetValueOrDefault(id);

    /// <summary>Saves a new version of the article and returns it.</summary>
    public Article Update(Article current, ArticleUpdate update) =>
        articles[current.Id] = new Article(current.Id, update.Title, update.Body, current.Version + 1);
}
