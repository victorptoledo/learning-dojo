namespace Dojo.Library.Domain;

/// <summary>Who may borrow, and for how long. Pure: everything it needs comes in as arguments.</summary>
public sealed class LoanPolicy
{
    public const int MaxLoans = 3;
    public const int LoanDays = 14;

    public void CheckCanBorrow(IReadOnlyList<Loan> current, DateOnly today)
    {
        if (current.Any(loan => loan.IsOverdue(today)))
        {
            throw new LoanRefusedException("member has an overdue loan");
        }

        if (current.Count >= MaxLoans)
        {
            throw new LoanRefusedException($"member has {MaxLoans} loans");
        }
    }

    public DateOnly DueDate(DateOnly borrowedOn) => borrowedOn.AddDays(LoanDays);
}
