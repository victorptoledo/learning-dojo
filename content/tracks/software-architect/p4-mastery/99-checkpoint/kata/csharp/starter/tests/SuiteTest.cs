using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

/// <summary>The ratchet: the build fails on a new violation and asks you to drop the fixed ones.</summary>
public class SuiteTest
{
    private readonly string[] baseline =
        [.. File.ReadAllLines(KataFolder.PathOf("fitness-baseline.txt")).Where(line => line.Trim() != "")];

    private readonly IReadOnlyList<string> current = ArchitectureRules.Violations(ClassGraph.Scan("Dojo.Shop"));

    [Fact]
    public void NoNewViolations()
    {
        var added = string.Join("; ", current.Except(baseline));
        Assert.True(added == "", $"new violations, fix them and do not add them to the baseline: {added}");
    }

    [Fact]
    public void TheBaselineHasNoFixedViolations()
    {
        var done = string.Join("; ", baseline.Except(current));
        Assert.True(done == "", $"fixed violations, remove them so they cannot come back: {done}");
    }
}
