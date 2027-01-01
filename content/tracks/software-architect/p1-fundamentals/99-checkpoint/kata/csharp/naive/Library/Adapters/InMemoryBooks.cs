using Dojo.Library.Domain;

namespace Dojo.Library.Adapters;

/// <summary>Driven adapter: the catalogue, in memory.</summary>
public sealed class InMemoryBooks : IBooks
{
    private readonly Dictionary<string, Book> books = [];

    public void Add(Book book) => books[book.Isbn] = book;

    public Book? Find(string isbn) => books.GetValueOrDefault(isbn);
}
