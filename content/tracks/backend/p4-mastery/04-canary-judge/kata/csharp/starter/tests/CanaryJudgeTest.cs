using Xunit;

namespace Dojo.Tests;

public sealed class CanaryJudgeTest
{
    [Fact]
    public void AHealthyCanaryIsPromoted()
    {
        var verdict = CanaryJudge.Judge(
            new Window(1_000, 10, [100, 120, 140]),
            new Window(1_000, 11, [100, 125, 145]),
            new Thresholds(500, 0.01, 0.2));
        Assert.Equal(Decision.Promote, verdict.Decision);
        Assert.Empty(verdict.Reasons);
    }

    [Fact]
    public void ALegacyOrderIsTranslated()
    {
        var record = new Dictionary<string, string>
        {
            ["ORD_ID"] = "A-1001  ",
            ["CUST_NM"] = "ACME LTD            ",
            ["STAT_CD"] = "C",
            ["AMT"] = "000012345",
        };
        Assert.Equal(new Order("A-1001", "ACME LTD", OrderStatus.Closed, 12_345), LegacyOrders.Translate(record));
    }
}
