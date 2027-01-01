using System.Diagnostics;
using System.Xml.Linq;
using Xunit;

namespace Dojo.Tests;

/// <summary>Runs your PricingTest against the real rules and against each mutant.</summary>
public sealed class SharpenerGradingTest
{
    /// <summary>Starts this test program again, for your class only.</summary>
    private static async Task<(int Tests, int Failures)> RunYourTests(string bug = "")
    {
        var report = Path.GetTempFileName();
        try
        {
            var start = new ProcessStartInfo(
                Environment.ProcessPath ?? "", ["-class", "Dojo.Tests.PricingTest", "-noLogo", "-noColor", "-xml", report])
            {
                RedirectStandardOutput = true,
            };
            start.Environment[MutantPricing.Variable] = bug;
            using var run = Process.Start(start) ?? throw new InvalidOperationException("your tests did not start");
            var output = await run.StandardOutput.ReadToEndAsync(TestContext.Current.CancellationToken);
            await run.WaitForExitAsync(TestContext.Current.CancellationToken);
            Assert.True(new FileInfo(report).Length > 0, $"your tests did not run: {output}");
            var assembly = XDocument.Load(report).Descendants("assembly").Single();
            var tests = (int?)assembly.Attribute("total") ?? 0;
            Assert.True(tests > 0, $"your tests did not run: {output}");
            return (tests, (int?)assembly.Attribute("failed") ?? 0);
        }
        finally
        {
            File.Delete(report);
        }
    }

    [Fact]
    public async Task YourTestsPassAgainstTheRealRules()
    {
        var (_, failures) = await RunYourTests();
        Assert.True(failures == 0, "a test fails against the correct implementation");
    }

    [Fact]
    public async Task YouWroteAtLeastSixTests()
    {
        var (tests, _) = await RunYourTests();
        Assert.True(tests >= 6, $"found {tests} tests");
    }

    [Theory]
    [InlineData("bulk-boundary", "exactly 10 units")]
    [InlineData("unit-rounding", "a bulk line whose unit price is not a multiple of 10")]
    [InlineData("quantity-zero", "a line with 0 units")]
    [InlineData("quantity-101", "a line with 101 units")]
    [InlineData("empty-cart", "no lines at all")]
    [InlineData("coupon-boundary", "a subtotal of exactly 5 000 with SAVE5")]
    [InlineData("unknown-coupon", "a coupon that does not exist")]
    [InlineData("gold-before-coupon", "a Gold order just above 5 000 with SAVE5")]
    [InlineData("gold-rounding", "a Gold amount whose 95 % ends in .5 or more")]
    [InlineData("shipping-boundary", "an amount of exactly 3 000")]
    public async Task KillsTheMutant(string bug, string hint)
    {
        var (_, failures) = await RunYourTests(bug);
        Assert.True(failures > 0, $"mutant '{bug}' survived: no test failed. Hint: {hint}");
    }
}
