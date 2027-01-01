using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class CyclesAndRatchetGradingTest
{
    private static string[] CyclesOf(params (string Name, string[] Uses)[] entries)
    {
        var graph = entries.ToDictionary(entry => entry.Name, IReadOnlySet<string> (entry) => entry.Uses.ToHashSet());
        return [.. Cycles.Find(graph).Select(cycle => string.Join(" ", cycle))];
    }

    [Fact]
    public void ALineHasNoCycle() => Assert.Empty(CyclesOf(("a", ["b"]), ("b", ["c"]), ("c", [])));

    [Fact]
    public void ALongCycleIsOneGroup() =>
        Assert.Equal(["x y z"], CyclesOf(("z", ["y"]), ("y", ["x"]), ("x", ["z", "w"]), ("w", [])));

    [Fact]
    public void TwoSeparateCyclesAreSortedByTheirFirstName() => Assert.Equal(
        ["a b", "m n"],
        CyclesOf(("m", ["n"]), ("n", ["m", "b"]), ("b", ["a"]), ("a", ["b"]), ("q", ["m"])));

    [Fact]
    public void ATargetMissingFromTheKeysIsNotAProblem() => Assert.Empty(CyclesOf(("a", ["elsewhere"])));

    [Fact]
    public void TheRatchetFailsOnlyOnNewViolations()
    {
        var same = Ratchet.Check(new HashSet<string> { "x", "y" }, new HashSet<string> { "y", "x" });
        Assert.True(same.Passes);
        Assert.Empty(same.Fixed);
        var better = Ratchet.Check(new HashSet<string> { "x", "y", "a" }, new HashSet<string> { "y" });
        Assert.True(better.Passes);
        Assert.Equal(["a", "x"], better.Fixed);
        var worse = Ratchet.Check(new HashSet<string> { "x" }, new HashSet<string> { "x", "q", "b" });
        Assert.False(worse.Passes);
        Assert.Equal(["b", "q"], worse.NewViolations);
        Assert.Empty(worse.Fixed);
    }
}
