using Dojo.Library.Adapters;
using Dojo.Library.Domain;

namespace Dojo.Library.Application;

/// <summary>The use case: a member borrows a book.</summary>
public sealed class BorrowBook(InMemoryBooks books)
{
    private readonly LoanPolicy policy = new();

    public Loan Borrow(string memberId, string isbn)
    {
        if (books.Find(isbn) is null)
        {
            throw new ArgumentException($"unknown book {isbn}");
        }

        if (InMemoryLoans.Instance.ByIsbn(isbn) is not null)
        {
            throw new LoanRefusedException($"already on loan: {isbn}");
        }

        policy.CheckCanBorrow(memberId);
        var loan = new Loan(isbn, memberId, DateOnly.FromDateTime(DateTime.Now), policy.DueDate());
        InMemoryLoans.Instance.Add(loan);
        Console.WriteLine($"loan of {isbn} to {memberId}");
        ConsoleNotifier.Send(memberId, $"Due back on {loan.DueOn:yyyy-MM-dd}");
        return loan;
    }
}
