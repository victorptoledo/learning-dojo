namespace Dojo;

/// <summary>The overdue report, on its own: it only reads loans.</summary>
public static class OverdueReport
{
    public static string Render(IEnumerable<Loan> loans, DateOnly today)
    {
        var late = loans.Where(loan => loan.DaysLate(today) > 0)
            .OrderBy(loan => loan.Member.Id, StringComparer.Ordinal)
            .ThenBy(loan => loan.Book.Isbn, StringComparer.Ordinal)
            .Select(loan => $"{loan.Member.Id} {loan.Book.Title} ({loan.DaysLate(today)} days)")
            .ToList();
        return late.Count == 0 ? "Nothing overdue" : $"Overdue on {today:yyyy-MM-dd}:\n- " + string.Join("\n- ", late);
    }
}
