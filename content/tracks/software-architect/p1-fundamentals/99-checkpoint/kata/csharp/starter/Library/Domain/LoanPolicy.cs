using Dojo.Library.Adapters;

namespace Dojo.Library.Domain;

/// <summary>Who may borrow, and for how long.</summary>
public sealed class LoanPolicy
{
    public const int MaxLoans = 3;
    public const int LoanDays = 14;

    public void CheckCanBorrow(string memberId)
    {
        var current = InMemoryLoans.Instance.ByMember(memberId);
        var today = DateOnly.FromDateTime(DateTime.Now);
        if (current.Any(loan => loan.IsOverdue(today)))
        {
            throw new LoanRefusedException("member has an overdue loan");
        }

        if (current.Count >= MaxLoans)
        {
            throw new LoanRefusedException($"member has {MaxLoans} loans");
        }
    }

    public DateOnly DueDate() => DateOnly.FromDateTime(DateTime.Now).AddDays(LoanDays);
}
