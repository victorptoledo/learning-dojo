namespace Dojo;

public sealed record Author(long Id, string Name, string? Country);

public sealed record Book(long Id, string Title, int Year, long AuthorId);

/// <summary>
/// The data behind the schema. Every method is one round trip to the database. Ids that do not
/// exist, and authors without books, are not in the answer.
/// </summary>
public interface IStore
{
    Task<IReadOnlyList<Book>> BooksAsync(int first);

    Task<IReadOnlyDictionary<long, Book>> BooksByIdsAsync(IReadOnlySet<long> ids);

    Task<IReadOnlyDictionary<long, Author>> AuthorsByIdsAsync(IReadOnlySet<long> ids);

    Task<IReadOnlyDictionary<long, IReadOnlyList<Book>>> BooksByAuthorIdsAsync(IReadOnlySet<long> ids);
}

/// <summary>Records every call in Calls, such as "AuthorsByIds 1,2". Written for you.</summary>
public sealed class InMemoryStore(IEnumerable<Book> books, IEnumerable<Author> authors) : IStore
{
    private readonly List<Book> books = [.. books.OrderBy(book => book.Id)];
    private readonly List<Author> authors = [.. authors];
    private readonly List<string> calls = [];

    public IReadOnlyList<string> Calls => calls;

    public async Task<IReadOnlyList<Book>> BooksAsync(int first)
    {
        calls.Add($"Books {first}");
        await Task.Yield();
        return [.. books.Take(first)];
    }

    public async Task<IReadOnlyDictionary<long, Book>> BooksByIdsAsync(IReadOnlySet<long> ids)
    {
        Record("BooksByIds", ids);
        await Task.Yield();
        return books.Where(book => ids.Contains(book.Id)).ToDictionary(book => book.Id);
    }

    public async Task<IReadOnlyDictionary<long, Author>> AuthorsByIdsAsync(IReadOnlySet<long> ids)
    {
        Record("AuthorsByIds", ids);
        await Task.Yield();
        return authors.Where(author => ids.Contains(author.Id)).ToDictionary(author => author.Id);
    }

    public async Task<IReadOnlyDictionary<long, IReadOnlyList<Book>>> BooksByAuthorIdsAsync(IReadOnlySet<long> ids)
    {
        Record("BooksByAuthorIds", ids);
        await Task.Yield();
        return books.Where(book => ids.Contains(book.AuthorId))
            .GroupBy(book => book.AuthorId)
            .ToDictionary(group => group.Key, IReadOnlyList<Book> (group) => [.. group]);
    }

    private void Record(string method, IEnumerable<long> ids) =>
        calls.Add($"{method} {string.Join(',', ids.Order())}");
}
