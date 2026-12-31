using Dojo.Library.Domain;

namespace Dojo.Library.Application;

/// <summary>The use case: a member borrows a book.</summary>
public sealed class BorrowBook(IBooks books, ILoans loans, INotifier notifier, TimeProvider clock)
{
    private readonly LoanPolicy policy = new();

    public Loan Borrow(string memberId, string isbn)
    {
        if (books.Find(isbn) is null)
        {
            throw new ArgumentException($"unknown book {isbn}");
        }

        if (loans.ByIsbn(isbn) is not null)
        {
            throw new LoanRefusedException($"already on loan: {isbn}");
        }

        var today = DateOnly.FromDateTime(clock.GetUtcNow().UtcDateTime);
        policy.CheckCanBorrow(loans.ByMember(memberId), today);
        var loan = new Loan(isbn, memberId, today, policy.DueDate(today));
        loans.Add(loan);
        notifier.Send(memberId, $"Due back on {loan.DueOn:yyyy-MM-dd}");
        return loan;
    }
}
