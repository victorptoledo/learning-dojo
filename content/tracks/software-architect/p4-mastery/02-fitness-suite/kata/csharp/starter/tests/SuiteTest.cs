using Dojo.Fitness;
using System.Runtime.CompilerServices;
using Xunit;

namespace Dojo.Tests;

public class SuiteTest
{
    [Fact]
    public void TheAppAddsNoNewViolations()
    {
        var current = FitnessSuite.Violations(ClassGraph.Scan("Dojo.App"), ClassGraph.AbstractTypes("Dojo.App"));
        var result = Ratchet.Check(Baseline(), current.ToHashSet());
        Assert.True(result.Passes, $"new violations: {string.Join("; ", result.NewViolations)}");
        Assert.True(result.Fixed.Count == 0, $"remove from the baseline: {string.Join("; ", result.Fixed)}");
    }

    /// <summary>The compiler fills in the path of this file, which leads to the kata's folder.</summary>
    private static HashSet<string> Baseline([CallerFilePath] string thisFile = "")
    {
        var kata = Path.GetDirectoryName(Path.GetDirectoryName(thisFile))!;
        return [.. File.ReadAllLines(Path.Combine(kata, "fitness-baseline.txt")).Where(line => line.Trim() != "")];
    }
}
