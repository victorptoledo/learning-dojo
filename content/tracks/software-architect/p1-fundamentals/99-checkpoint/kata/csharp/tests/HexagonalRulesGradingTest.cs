using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class HexagonalRulesGradingTest
{
    private static Dictionary<string, IReadOnlySet<string>> Graph(params (string Type, string[] Uses)[] entries) =>
        entries.ToDictionary(entry => entry.Type, entry => (IReadOnlySet<string>)entry.Uses.ToHashSet());

    [Fact]
    public void ACleanHexagonHasNoViolations() => Assert.Empty(HexagonalRules.Violations(
        Graph(
            ("A.Domain.Loan", ["System.DateOnly"]),
            ("A.Domain.ILoans", ["A.Domain.Loan"]),
            ("A.Application.Borrow", ["A.Domain.ILoans", "System.TimeProvider"]),
            ("A.Adapters.MemLoans", ["A.Domain.ILoans", "ambient"]),
            ("A.App", ["A.Adapters.MemLoans", "A.Application.Borrow", "ambient"])),
        "A"));

    [Fact]
    public void TheDomainUsesNeitherTheApplicationNorTheOuterRing() => Assert.Equal(
        [
            "A.Domain.Policy -> A.Adapters.Db.MemLoans",
            "A.Domain.Policy -> A.App",
            "A.Domain.Policy -> A.Application.Borrow",
        ],
        HexagonalRules.Violations(
            Graph(("A.Domain.Policy", ["A.Application.Borrow", "A.Adapters.Db.MemLoans", "A.App", "A.Domain.Loan"])), "A"));

    [Fact]
    public void TheApplicationUsesNoAdapterAndNotTheCompositionRoot() => Assert.Equal(
        [
            "A.Application.Borrow -> A.Adapters.Console",
            "A.Application.Borrow -> A.Library",
            "A.Application.Sub.Return -> A.Adapters.MemLoans",
        ],
        HexagonalRules.Violations(
            Graph(
                ("A.Application.Borrow", ["A.Adapters.Console", "A.Library", "A.Domain.Loan"]),
                ("A.Application.Sub.Return", ["A.Adapters.MemLoans"])),
            "A"));

    [Fact]
    public void TheCoreDoesNotTouchTheConsoleOrTheClock() => Assert.Equal(
        ["A.Application.Borrow -> ambient", "A.Domain.Policy -> ambient"],
        HexagonalRules.Violations(
            Graph(("A.Domain.Policy", ["ambient"]), ("A.Application.Borrow", ["ambient", "System.String"]), ("A.App", ["ambient"])),
            "A"));

    [Fact]
    public void OnlyTypesDirectlyInTheRootAreTheCompositionRoot() => Assert.Empty(HexagonalRules.Violations(
        Graph(
            ("A.Application.Borrow", ["A.Domain.Loan", "A.DomainExtra.Thing", "B.Other"]),
            ("A.Domain.Loan", ["A.Domain.Sub.Money"])),
        "A"));
}
