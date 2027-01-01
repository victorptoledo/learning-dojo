using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class ModuleRulesGradingTest
{
    private static Dictionary<string, IReadOnlySet<string>> Graph(params (string Type, string[] Uses)[] entries) =>
        entries.ToDictionary(entry => entry.Type, entry => (IReadOnlySet<string>)entry.Uses.ToHashSet());

    [Fact]
    public void UsesOfAnotherModulesApiAreAllowed() => Assert.Empty(ModuleRules.Violations(
        Graph(
            ("R.A.Internal.Service", ["R.B.Api.IPort", "R.B.Api.Model.View", "R.A.Internal.Table"]),
            ("R.B.Internal.Impl", ["R.B.Api.IPort", "R.B.Internal.Table"])),
        "R", "A", "B"));

    [Fact]
    public void UsesOfAnotherModulesInternalsAreViolations() => Assert.Equal(
        [
            "R.A.Internal.Service -> R.B.Facade",
            "R.A.Internal.Service -> R.B.Internal.Table",
            "R.B.Api.IPort -> R.A.Internal.Thing",
        ],
        ModuleRules.Violations(
            Graph(("R.A.Internal.Service", ["R.B.Internal.Table", "R.B.Facade"]), ("R.B.Api.IPort", ["R.A.Internal.Thing"])),
            "R", "A", "B"));

    [Fact]
    public void AnApiMustNotExposeItsOwnInternals() => Assert.Equal(
        ["R.A.Api.View -> R.A.Internal.Row"],
        ModuleRules.Violations(
            Graph(("R.A.Api.View", ["R.A.Internal.Row", "R.A.Api.Other"]), ("R.A.Internal.Row", ["R.A.Api.View"])),
            "R", "A", "B"));

    [Fact]
    public void UsesOutsideTheModulesAreNotChecked() => Assert.Empty(ModuleRules.Violations(
        Graph(
            ("R.App", ["R.A.Internal.Service", "R.B.Internal.Impl"]),
            ("R.A.Internal.Service", ["R.App", "System.String", "R.Shared.Money"]),
            ("R.Shared.Money", ["R.B.Internal.Impl"])),
        "R", "A", "B"));

    [Fact]
    public void ModulesWithSimilarNamesAreDifferentModules() => Assert.Equal(
        ["R.A.Internal.Service -> R.Ab.Internal.Thing", "R.A.Internal.Service -> R.B.Apix.Thing"],
        ModuleRules.Violations(
            Graph(("R.A.Internal.Service", ["R.Ab.Internal.Thing", "R.B.Apix.Thing"])), "R", "A", "B", "Ab"));
}
