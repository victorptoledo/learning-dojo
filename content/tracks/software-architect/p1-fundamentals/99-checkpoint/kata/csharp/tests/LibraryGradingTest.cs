using Dojo.Library.Adapters;
using Dojo.Library.Domain;
using Dojo.Library;
using System.Reflection;
using Xunit;

namespace Dojo.Tests;

public class LibraryGradingTest
{
    private static readonly IReadOnlyDictionary<string, IReadOnlySet<string>> Graph = GradingGraph.Scan("Dojo.Library");

    private readonly TestClock clock = new();
    private readonly Outbox outbox = new();
    private readonly App library;

    public LibraryGradingTest() => library = NewLibrary();

    /// <summary>A clock the test moves forward.</summary>
    private sealed class TestClock : TimeProvider
    {
        private DateTimeOffset now = new(2026, 3, 1, 10, 0, 0, TimeSpan.Zero);

        public void AdvanceDays(int days) => now = now.AddDays(days);

        public override DateTimeOffset GetUtcNow() => now;
    }

    private sealed class Outbox : INotifier
    {
        public List<string> Sent { get; } = [];

        public void Send(string memberId, string message) => Sent.Add($"{memberId}: {message}");
    }

    private App NewLibrary()
    {
        var app = App.Create(clock, outbox);
        foreach (var isbn in new[] { "b1", "b2", "b3", "b4", "b5" })
        {
            app.Books.Add(new Book(isbn, $"Book {isbn}"));
        }

        return app;
    }

    private static IEnumerable<string> Uses(string prefix, Func<string, bool> forbidden) =>
        from entry in Graph
        where entry.Key.StartsWith(prefix)
        from used in entry.Value
        where forbidden(used)
        select $"{entry.Key} -> {used}";

    private static bool IsOuter(string name) =>
        name.StartsWith("Dojo.Library.Adapters.") || name == "Dojo.Library.App" || name == "ambient";

    [Fact]
    public void Structure_TheDomainUsesOnlyItself()
    {
        Assert.True(Graph.ContainsKey("Dojo.Library.Domain.LoanPolicy"), "the scan found no library types");
        Assert.Empty(Uses("Dojo.Library.Domain.", used => IsOuter(used) || used.StartsWith("Dojo.Library.Application.")));
    }

    [Fact]
    public void Structure_TheApplicationUsesNoAdapter() => Assert.Empty(Uses("Dojo.Library.Application.", IsOuter));

    [Fact]
    public void ThePortsAreInterfacesTheAdaptersImplement()
    {
        Assert.All([typeof(IBooks), typeof(ILoans), typeof(INotifier)], port => Assert.True(port.IsInterface, port.Name));
        Assert.True(typeof(ILoans).IsAssignableFrom(typeof(InMemoryLoans)), "InMemoryLoans should implement ILoans");
    }

    [Fact]
    public void InMemoryLoansIsNoLongerAGlobal() => Assert.DoesNotContain(
        typeof(InMemoryLoans).GetFields(BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic),
        field => field.FieldType == typeof(InMemoryLoans));

    [Fact]
    public void TwoLibrariesDoNotShareLoans()
    {
        library.BorrowBook.Borrow("ada", "b1");
        NewLibrary().BorrowBook.Borrow("bob", "b1");
    }

    [Fact]
    public void ALoanRunsFourteenDaysFromTheClock()
    {
        Assert.Equal(
            new Loan("b1", "ada", new DateOnly(2026, 3, 1), new DateOnly(2026, 3, 15)),
            library.BorrowBook.Borrow("ada", "b1"));
        Assert.Equal(["ada: Due back on 2026-03-15"], outbox.Sent);
    }

    [Fact]
    public void UnknownAndLentBooksAreRefused()
    {
        var unknown = Assert.ThrowsAny<ArgumentException>(() => library.BorrowBook.Borrow("ada", "nope"));
        Assert.Equal("unknown book nope", unknown.Message);
        library.BorrowBook.Borrow("ada", "b1");
        var lent = Assert.Throws<LoanRefusedException>(() => library.BorrowBook.Borrow("bob", "b1"));
        Assert.Equal("already on loan: b1", lent.Message);
    }

    [Fact]
    public void AFourthLoanIsRefused()
    {
        library.BorrowBook.Borrow("ada", "b1");
        library.BorrowBook.Borrow("ada", "b2");
        library.BorrowBook.Borrow("ada", "b3");
        var refused = Assert.Throws<LoanRefusedException>(() => library.BorrowBook.Borrow("ada", "b4"));
        Assert.Equal("member has 3 loans", refused.Message);
        library.BorrowBook.Borrow("bob", "b4");
    }

    [Fact]
    public void AnOverdueLoanBlocksNewLoansBeforeTheCountDoes()
    {
        library.BorrowBook.Borrow("ada", "b1");
        clock.AdvanceDays(14);
        library.BorrowBook.Borrow("ada", "b2");
        library.BorrowBook.Borrow("ada", "b3");
        clock.AdvanceDays(1);
        var refused = Assert.Throws<LoanRefusedException>(() => library.BorrowBook.Borrow("ada", "b4"));
        Assert.Equal("member has an overdue loan", refused.Message);
    }

    [Fact]
    public void AnOnTimeReturnCostsNothingAndSendsNothing()
    {
        library.BorrowBook.Borrow("ada", "b1");
        clock.AdvanceDays(14);
        Assert.Equal(0, library.ReturnBook.GiveBack("b1"));
        Assert.Single(outbox.Sent);
        library.BorrowBook.Borrow("bob", "b1");
    }

    [Fact]
    public void ALateReturnIsChargedAndTold()
    {
        library.BorrowBook.Borrow("ada", "b1");
        clock.AdvanceDays(17);
        Assert.Equal(75, library.ReturnBook.GiveBack("b1"));
        Assert.Equal("ada: Late fee: 75 cents", outbox.Sent[^1]);
    }

    [Fact]
    public void TheLateFeeIsCapped()
    {
        library.BorrowBook.Borrow("ada", "b1");
        clock.AdvanceDays(200);
        Assert.Equal(1000, library.ReturnBook.GiveBack("b1"));
    }

    [Fact]
    public void ReturningABookThatIsNotLentFails()
    {
        var error = Assert.ThrowsAny<ArgumentException>(() => library.ReturnBook.GiveBack("b1"));
        Assert.Equal("not on loan: b1", error.Message);
    }

    [Fact]
    public void ThePolicyIsPure()
    {
        var policy = new LoanPolicy();
        var today = new DateOnly(2026, 1, 10);
        Assert.Equal(new DateOnly(2026, 1, 24), policy.DueDate(today));
        policy.CheckCanBorrow([], today);
        var late = new Loan("x", "ada", new DateOnly(2025, 12, 1), new DateOnly(2025, 12, 15));
        Assert.Throws<LoanRefusedException>(() => policy.CheckCanBorrow([late], today));
    }
}
