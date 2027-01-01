using Dojo.Library.Adapters;
using Dojo.Library.Application;
using Dojo.Library.Domain;

namespace Dojo.Library;

/// <summary>The wired library, and the composition root: the one place that knows the adapters.</summary>
public sealed record App(BorrowBook BorrowBook, ReturnBook ReturnBook, InMemoryBooks Books)
{
    public static App Create(TimeProvider clock, INotifier notifier)
    {
        var books = new InMemoryBooks();
        var loans = new InMemoryLoans();
        return new App(
            new BorrowBook(books, loans, notifier, clock), new ReturnBook(loans, notifier, clock), books);
    }
}
