namespace Dojo;

public sealed record Book(string Isbn, string Title);

/// <summary>The type is still the string it was: MemberType only checks it.</summary>
public sealed record Member(string Id, string Type);

public sealed record Loan(Member Member, Book Book, DateOnly Due)
{
    public long DaysLate(DateOnly today) => Math.Max(0, today.DayNumber - Due.DayNumber);
}
