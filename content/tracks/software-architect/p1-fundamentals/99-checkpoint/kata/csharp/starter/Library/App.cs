using Dojo.Library.Adapters;
using Dojo.Library.Application;

namespace Dojo.Library;

/// <summary>The wired library, and the composition root: the one place that knows the adapters.</summary>
public sealed record App(BorrowBook BorrowBook, ReturnBook ReturnBook, InMemoryBooks Books)
{
    public static App Create()
    {
        var books = new InMemoryBooks();
        return new App(new BorrowBook(books), new ReturnBook(), books);
    }
}
