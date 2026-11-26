using Xunit;

namespace Dojo.Tests;

/// <summary>
/// These tests describe the design you are refactoring towards, so they do not compile
/// until ISaleSource, DailyTotals and the new DailyReport constructor exist (see README.md).
/// </summary>
public class DailyReportTests
{
    private static readonly DateOnly Day = new(2026, 3, 14);
    private static readonly TimeProvider Clock = new FixedClock(new DateTimeOffset(2026, 3, 14, 10, 0, 0, TimeSpan.Zero), TimeZoneInfo.Utc);

    [Fact]
    public void Totals_are_printed_per_product_in_name_order()
    {
        var source = new ListSource(new Sale("tea", Day, 300), new Sale("coffee", Day, 350), new Sale("coffee", Day, 355));
        var report = new DailyReport(source, Clock);

        Assert.Equal("Sales on 2026-03-14\ncoffee: 7.05\ntea: 3.00\nTOTAL: 10.05", report.Render());
    }

    [Fact]
    public void A_day_without_sales_says_so()
    {
        Assert.Equal("No sales on 2026-03-14", new DailyReport(new ListSource(), Clock).Render());
    }

    [Fact]
    public void The_totals_can_be_computed_without_any_report()
    {
        var totals = DailyTotals.Of(Day, [new Sale("tea", Day, 300), new Sale("tea", Day, 250)]);
        Assert.Equal(550, totals.GrandTotal);
        Assert.Equal(550, totals.ByProduct["tea"]);
    }

    /// <summary>A fake ISaleSource holding a fixed list.</summary>
    private sealed class ListSource(params Sale[] sales) : ISaleSource
    {
        public IReadOnlyList<Sale> SalesOn(DateOnly day) => [.. sales.Where(sale => sale.Day == day)];
    }

    /// <summary>A clock stopped at one instant, read in one time zone.</summary>
    private sealed class FixedClock(DateTimeOffset now, TimeZoneInfo zone) : TimeProvider
    {
        public override DateTimeOffset GetUtcNow() => now.ToUniversalTime();

        public override TimeZoneInfo LocalTimeZone => zone;
    }
}
