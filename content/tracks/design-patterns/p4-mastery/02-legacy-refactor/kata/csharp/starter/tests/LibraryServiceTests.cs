using Xunit;

namespace Dojo.Tests;

/// <summary>
/// Characterisation tests: they pin today's behaviour, so they pass before and after the
/// refactoring. Keep them green after every small step.
/// </summary>
public class LibraryServiceTests
{
    private static readonly DateOnly Day = new(2026, 1, 5);

    private static LibraryService Library()
    {
        var library = new LibraryService();
        library.AddBook("111", "Dune");
        library.AddBook("222", "Emma");
        library.AddMember("sam", "student");
        library.AddMember("pat", "staff");
        library.AddMember("gus", "guest");
        return library;
    }

    [Fact]
    public void Loan_periods_depend_on_the_member_type()
    {
        var library = Library();
        Assert.Equal(Day.AddDays(14), library.Borrow("sam", "111", Day));
        Assert.Equal(Day.AddDays(7), library.Borrow("gus", "222", Day));
        Assert.Equal(["sam: you borrowed \"Dune\", due 2026-01-19", "gus: you borrowed \"Emma\", due 2026-01-12"], library.Outbox());
    }

    [Fact]
    public void Late_returns_cost_by_member_type()
    {
        var library = Library();
        library.Borrow("sam", "111", Day);
        Assert.Equal(30, library.GiveBack("sam", "111", Day.AddDays(17)));
        library.Borrow("gus", "111", Day);
        Assert.Equal(150, library.GiveBack("gus", "111", Day.AddDays(10)));
        Assert.Equal(30, library.Fines("sam"));
        Assert.Equal("gus: \"Dune\" was 3 days late, fee 1.50", library.Outbox()[^1]);
    }

    [Fact]
    public void The_overdue_report_lists_late_loans()
    {
        var library = Library();
        library.Borrow("gus", "111", Day);
        library.Borrow("pat", "222", Day);
        Assert.Equal("Overdue on 2026-01-20:\n- gus Dune (8 days)", library.OverdueReport(Day.AddDays(15)));
        Assert.Equal("Nothing overdue", library.OverdueReport(Day));
        Assert.Throws<InvalidOperationException>(() => library.Borrow("sam", "111", Day));
    }
}
