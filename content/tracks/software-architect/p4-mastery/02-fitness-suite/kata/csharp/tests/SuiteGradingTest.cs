using Dojo.Fitness;
using System.Globalization;
using Xunit;

namespace Dojo.Tests;

public class SuiteGradingTest
{
    private static readonly IReadOnlySet<string> Nothing = new HashSet<string>();

    [Fact]
    public void TheSuiteReportsCyclesAndNamespacesFarFromTheMainSequence()
    {
        var graph = new Dictionary<string, IReadOnlySet<string>>
        {
            ["S.D.User"] = new HashSet<string> { "S.C.Base", "S.C.Rule" },
            ["S.A.One"] = new HashSet<string> { "S.B.Two" },
            ["S.B.Two"] = new HashSet<string> { "S.A.One" },
            ["S.C.Base"] = Nothing,
            ["S.C.Rule"] = Nothing,
        };
        Assert.Equal(["cycle: S.A, S.B", "main sequence: S.C D=1.00"], FitnessSuite.Violations(graph, Nothing));
    }

    [Fact]
    public void OnlyDistancesAboveTheLimitAreReportedInEveryCulture()
    {
        string[] types = ["T.A.A1", "T.A.C1", "T.A.C2", "T.A.C3", "T.B.A1", "T.B.C1"];
        var graph = types.ToDictionary(type => type, _ => Nothing);
        var before = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = new CultureInfo("") { NumberFormat = { NumberDecimalSeparator = "," } };
            var found = FitnessSuite.Violations(graph, new HashSet<string> { "T.A.A1", "T.B.A1" });
            Assert.Equal(["main sequence: T.A D=0.75"], found);
        }
        finally
        {
            CultureInfo.CurrentCulture = before;
        }
    }

    [Fact]
    public void TheRealAppMatchesItsBaseline()
    {
        var found = FitnessSuite.Violations(GradingGraph.Scan("Dojo.App"), GradingGraph.AbstractTypes("Dojo.App"));
        Assert.Equal(["cycle: Dojo.App.Store, Dojo.App.Web"], found);
    }
}
