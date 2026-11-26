using System.Text;

namespace Dojo;

/// <summary>
/// Prints today's sales per product. It works, but it decides where the sales come from,
/// what day it is, how to add them up and how to print them, all in one method, so nothing
/// here can be tested without the real database and the real clock.
/// </summary>
public class DailyReport
{
    public string Render()
    {
        var today = DateOnly.FromDateTime(DateTime.Now);
        var totals = new SortedDictionary<string, long>(StringComparer.Ordinal);
        long grand = 0;
        foreach (var sale in new SaleArchive().All())
        {
            if (sale.Day == today)
            {
                totals[sale.Product] = totals.GetValueOrDefault(sale.Product) + sale.Cents;
                grand += sale.Cents;
            }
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
