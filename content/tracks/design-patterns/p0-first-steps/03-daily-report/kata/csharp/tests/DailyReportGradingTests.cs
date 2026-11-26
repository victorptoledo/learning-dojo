using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class DailyReportGradingTests
{
    private static readonly DateOnly Day = new(2026, 3, 14);
    private static readonly DateTimeOffset Night = new(2026, 3, 14, 23, 30, 0, TimeSpan.Zero);
    private static readonly TimeProvider Clock = new FixedClock(Night, TimeZoneInfo.Utc);

    [Fact]
    public void The_report_asks_the_source_for_the_day_of_the_clock()
    {
        var source = new RecordingSource(new Sale("bagel", Day, 199));
        var text = new DailyReport(source, Clock).Render();
        Assert.Equal([Day], source.Asked);
        Assert.Equal("Sales on 2026-03-14\nbagel: 1.99\nTOTAL: 1.99", text);
    }

    [Fact]
    public void The_clock_zone_decides_the_day()
    {
        var tokyo = TimeZoneInfo.CreateCustomTimeZone("Tokyo", TimeSpan.FromHours(9), "Tokyo", "Tokyo");
        var report = new DailyReport(new RecordingSource(), new FixedClock(Night, tokyo));
        Assert.Equal("No sales on 2026-03-15", report.Render());
    }

    [Fact]
    public void Amounts_keep_two_decimals()
    {
        var source = new RecordingSource(new Sale("a", Day, 5), new Sale("b", Day, 1000), new Sale("c", Day, 12345));
        Assert.Equal("Sales on 2026-03-14\na: 0.05\nb: 10.00\nc: 123.45\nTOTAL: 133.50", new DailyReport(source, Clock).Render());
    }

    [Fact]
    public void Totals_ignore_other_days_and_cannot_be_changed()
    {
        var totals = DailyTotals.Of(Day, [new Sale("tea", Day, 300), new Sale("tea", Day.AddDays(-1), 999), new Sale("jam", Day, 450)]);
        Assert.Equal(750, totals.GrandTotal);
        Assert.Equal(["jam", "tea"], totals.ByProduct.Keys);
        Assert.Equal(Day, totals.Day);
        var writable = totals.ByProduct as IDictionary<string, long>;
        if (writable is not null)
        {
            Assert.ThrowsAny<NotSupportedException>(() => writable.Add("x", 1));
        }
    }

    [Fact]
    public void Structure_the_archive_is_one_sale_source_among_others()
    {
        Assert.True(typeof(ISaleSource).IsInterface, "ISaleSource must be an interface");
        Assert.True(typeof(ISaleSource).IsAssignableFrom(typeof(SaleArchive)), "SaleArchive must implement ISaleSource");
        Assert.True(IsRecord(typeof(DailyTotals)), "DailyTotals must be a record");
        var today = DateOnly.FromDateTime(DateTime.Now);
        var sales = new SaleArchive().SalesOn(today);
        Assert.Equal(3, sales.Count);
        Assert.All(sales, sale => Assert.Equal(today, sale.Day));
    }

    [Fact]
    public void Structure_the_report_depends_only_on_a_sale_source_and_a_clock()
    {
        Assert.Equal(
            new HashSet<Type> { typeof(ISaleSource), typeof(TimeProvider) },
            InstanceFieldTypes(typeof(DailyReport)).ToHashSet());
        var code = TypeBody(Code("DailyReport.cs"), "DailyReport");
        Assert.DoesNotMatch(@"DateTime(Offset)?\.(Now|Today|UtcNow)", code);
        Assert.True(Count(code, @"TimeProvider\.System\b") == 1, "only the production wiring (WithDefaults) may use TimeProvider.System");
        Assert.True(Count(code, @"new\s+SaleArchive\b") == 1, "only the production wiring (WithDefaults) may create a SaleArchive");
    }

    [Fact]
    public void Structure_the_report_neither_adds_up_nor_formats()
    {
        var code = TypeBody(Code("DailyReport.cs"), "DailyReport");
        foreach (var forbidden in new[] { @"\bforeach\b", @"\bfor\s*\(", @"\bwhile\s*\(", "StringBuilder", @"string\.(Format|Join|Concat)", @"\$""", @"\.Sum\(", @"\.Aggregate\(", @"\+=" })
        {
            Assert.False(
                System.Text.RegularExpressions.Regex.IsMatch(code, forbidden),
                $"DailyReport should delegate the arithmetic to DailyTotals and the layout to TextReport; found {forbidden}");
        }
        Assert.Equal("Sales on 2026-03-14\nx: 0.01\nTOTAL: 0.01", TextReport.Format(DailyTotals.Of(Day, [new Sale("x", Day, 1)])));
        Assert.Contains("coffee: 7.00", DailyReport.WithDefaults().Render());
    }

    private sealed class RecordingSource(params Sale[] sales) : ISaleSource
    {
        public List<DateOnly> Asked { get; } = [];

        public IReadOnlyList<Sale> SalesOn(DateOnly day)
        {
            Asked.Add(day);
            return [.. sales.Select(sale => sale with { Day = day })];
        }
    }

    private sealed class FixedClock(DateTimeOffset now, TimeZoneInfo zone) : TimeProvider
    {
        public override DateTimeOffset GetUtcNow() => now.ToUniversalTime();

        public override TimeZoneInfo LocalTimeZone => zone;
    }
}
