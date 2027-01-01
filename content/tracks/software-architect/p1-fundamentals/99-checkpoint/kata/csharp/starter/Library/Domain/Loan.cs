namespace Dojo.Library.Domain;

public sealed record Book(string Isbn, string Title);

/// <summary>A book lent to a member. Do not change it.</summary>
public sealed record Loan(string Isbn, string MemberId, DateOnly BorrowedOn, DateOnly DueOn)
{
    public bool IsOverdue(DateOnly today) => today > DueOn;

    /// <summary>25 cents per day after the due date, at most 1000.</summary>
    public long LateFeeCents(DateOnly returnedOn) =>
        Math.Clamp((returnedOn.DayNumber - DueOn.DayNumber) * 25L, 0, 1000);
}

/// <summary>A loan the library's rules do not allow.</summary>
public sealed class LoanRefusedException(string message) : Exception(message);
