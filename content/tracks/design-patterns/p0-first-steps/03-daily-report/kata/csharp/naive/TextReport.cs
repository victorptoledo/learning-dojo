namespace Dojo;

/// <summary>How the totals look on paper. Changing the layout only touches this class.</summary>
public static class TextReport
{
    public static string Format(DailyTotals totals)
    {
        var day = totals.Day.ToString("yyyy-MM-dd");
        if (totals.ByProduct.IsEmpty)
        {
            return $"No sales on {day}";
        }
        IEnumerable<string> lines =
        [
            $"Sales on {day}",
            .. totals.ByProduct.Select(entry => $"{entry.Key}: {Money(entry.Value)}"),
            $"TOTAL: {Money(totals.GrandTotal)}",
        ];
        return string.Join("\n", lines);
    }

    private static string Money(long cents) => $"{cents / 100}.{cents % 100:00}";
}
