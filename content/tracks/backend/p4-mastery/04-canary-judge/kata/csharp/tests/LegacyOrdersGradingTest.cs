using Xunit;

namespace Dojo.Tests;

public sealed class LegacyOrdersGradingTest
{
    /// <summary>A good record, with one field changed or (null) removed.</summary>
    private static Dictionary<string, string> Legacy(string field = "STAT_CD", string? value = "A")
    {
        var record = new Dictionary<string, string>
        {
            ["ORD_ID"] = "  B-7 ",
            ["CUST_NM"] = "Umbrella Corp       ",
            ["STAT_CD"] = "A",
            ["AMT"] = "000000500",
        };
        record.Remove(field);
        if (value is not null)
        {
            record[field] = value;
        }

        return record;
    }

    private static void AssertRejected(string field, string? value)
    {
        var error = Assert.Throws<LegacyDataException>(() => LegacyOrders.Translate(Legacy(field, value)));
        Assert.Contains(field, error.Message);
    }

    [Theory]
    [InlineData("A", OrderStatus.Open)]
    [InlineData("C", OrderStatus.Closed)]
    [InlineData("X", OrderStatus.Cancelled)]
    public void EveryStatusCodeHasAMeaning(string code, OrderStatus expected) =>
        Assert.Equal(expected, LegacyOrders.Translate(Legacy("STAT_CD", code)).Status);

    [Fact]
    public void AnUnknownStatusCodeIsRejected() => AssertRejected("STAT_CD", "Z");

    [Fact]
    public void AmountsAreNineDigitsOfCentsWithATrailingMinusForRefunds()
    {
        Assert.Equal(new Order("B-7", "Umbrella Corp", OrderStatus.Open, 500), LegacyOrders.Translate(Legacy()));
        Assert.Equal(-500, LegacyOrders.Translate(Legacy("AMT", "000000500-")).TotalCents);
        Assert.Equal(0, LegacyOrders.Translate(Legacy("AMT", "000000000")).TotalCents);
    }

    [Theory]
    [InlineData("12.50")]
    [InlineData("-000000500")]
    [InlineData("00000050")]
    [InlineData("0000000500")]
    [InlineData("000000500\n")]
    public void MalformedAmountsAreRejected(string amount) => AssertRejected("AMT", amount);

    [Theory]
    [InlineData("ORD_ID")]
    [InlineData("CUST_NM")]
    [InlineData("STAT_CD")]
    [InlineData("AMT")]
    public void AMissingOrBlankFieldIsNamed(string field)
    {
        AssertRejected(field, null);
        AssertRejected(field, "      ");
    }
}
