using System.Text;

namespace Dojo;

/// <summary>
/// Naive: the source and the clock are injected, so it is testable, but Render() still adds
/// up and formats by itself. The structure tests must catch it.
/// </summary>
public class DailyReport(ISaleSource source, TimeProvider clock)
{
    public static DailyReport WithDefaults() => new(new SaleArchive(), TimeProvider.System);

    public string Render()
    {
        var today = DateOnly.FromDateTime(clock.GetLocalNow().DateTime);
        var totals = new SortedDictionary<string, long>(StringComparer.Ordinal);
        long grand = 0;
        foreach (var sale in source.SalesOn(today))
        {
            totals[sale.Product] = totals.GetValueOrDefault(sale.Product) + sale.Cents;
            grand += sale.Cents;
        }
        if (totals.Count == 0)
        {
            return $"No sales on {today:yyyy-MM-dd}";
        }
        var output = new StringBuilder($"Sales on {today:yyyy-MM-dd}\n");
        foreach (var (product, cents) in totals)
        {
            output.Append($"{product}: {cents / 100}.{cents % 100:00}\n");
        }
        output.Append($"TOTAL: {grand / 100}.{grand % 100:00}");
        return output.ToString();
    }
}
