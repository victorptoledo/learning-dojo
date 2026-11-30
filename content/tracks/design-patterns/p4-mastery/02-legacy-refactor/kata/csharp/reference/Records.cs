namespace Dojo;

public sealed record Book(string Isbn, string Title);

public sealed record Member(string Id, MemberType Type);

public sealed record Loan(Member Member, Book Book, DateOnly Due)
{
    public long DaysLate(DateOnly today) => Math.Max(0, today.DayNumber - Due.DayNumber);
}
