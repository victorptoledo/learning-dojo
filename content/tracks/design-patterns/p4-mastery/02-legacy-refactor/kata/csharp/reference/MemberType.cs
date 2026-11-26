namespace Dojo;

/// <summary>
/// Replaces the member-type strings: every rule that varies by type lives here. A C# enum
/// cannot carry behaviour, so this is a class with one instance per type.
/// </summary>
public sealed class MemberType
{
    public static readonly MemberType Student = new("Student", 3, 14, daysLate => Math.Min(500, daysLate * 10));
    public static readonly MemberType Staff = new("Staff", 10, 28, _ => 0);
    public static readonly MemberType Guest = new("Guest", 1, 7, daysLate => daysLate * 50);

    private readonly Func<long, long> lateFee;

    private MemberType(string name, int maxLoans, int loanDays, Func<long, long> lateFee)
    {
        Name = name;
        MaxLoans = maxLoans;
        LoanDays = loanDays;
        this.lateFee = lateFee;
    }

    public static IReadOnlyList<MemberType> Values { get; } = [Student, Staff, Guest];

    public string Name { get; }
    public int MaxLoans { get; }
    public int LoanDays { get; }

    public static MemberType Parse(string text) =>
        Values.FirstOrDefault(type => type.Name.ToLowerInvariant() == text)
        ?? throw new ArgumentException($"unknown member type: {text}");

    public long LateFeeCents(long daysLate) => lateFee(daysLate);

    public override string ToString() => Name;
}
