using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class MetricsGradingTest
{
    private static Dictionary<string, IReadOnlySet<string>> Graph(params (string Type, string[] Uses)[] entries) =>
        entries.ToDictionary(entry => entry.Type, IReadOnlySet<string> (entry) => entry.Uses.ToHashSet());

    private static void AssertMetrics(NamespaceMetrics actual, int ca, int ce, double i, double a, double d)
    {
        Assert.Equal((ca, ce), (actual.Afferent, actual.Efferent));
        Assert.Equal(i, actual.Instability, 1e-9);
        Assert.Equal(a, actual.Abstractness, 1e-9);
        Assert.Equal(d, actual.Distance, 1e-9);
    }

    [Fact]
    public void MartinsMetricsForThreeNamespaces()
    {
        var graph = Graph(
            ("P.Web.Controller", ["P.Core.Service", "P.Api.IPort"]),
            ("P.Api.IPort", ["System.String"]),
            ("P.Api.Value", []),
            ("P.Core.Service", ["P.Api.IPort", "P.Api.Value", "System.Object", "ambient"]),
            ("P.Core.Helper", ["P.Api.Value"]));
        var metrics = Metrics.Of(graph, new HashSet<string> { "P.Api.IPort" });
        Assert.Equal(["P.Api", "P.Core", "P.Web"], metrics.Keys);
        AssertMetrics(metrics["P.Api"], 3, 0, 0, 0.5, 0.5);
        AssertMetrics(metrics["P.Core"], 1, 2, 2.0 / 3, 0, 1.0 / 3);
        AssertMetrics(metrics["P.Web"], 0, 2, 1, 0, 0);
    }

    [Fact]
    public void AnIsolatedNamespaceHasZeroInstability()
    {
        var metrics = Metrics.Of(Graph(("Q.Alone.Thing", ["System.Object"])), new HashSet<string>());
        AssertMetrics(metrics["Q.Alone"], 0, 0, 0, 0, 1);
    }

    [Fact]
    public void EachTypeCountsOnceHoweverManyUsesItHas()
    {
        var graph = Graph(
            ("R.A.One", ["R.B.X", "R.B.Y"]), ("R.A.Two", ["R.B.X"]), ("R.B.X", []), ("R.B.Y", []));
        var metrics = Metrics.Of(graph, new HashSet<string> { "R.B.X", "R.B.Y" });
        AssertMetrics(metrics["R.A"], 0, 2, 1, 0, 0);
        AssertMetrics(metrics["R.B"], 2, 0, 0, 1, 0);
    }
}
