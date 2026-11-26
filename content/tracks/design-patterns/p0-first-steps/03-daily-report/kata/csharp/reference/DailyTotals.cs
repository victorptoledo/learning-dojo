using System.Collections.Immutable;

namespace Dojo;

/// <summary>The arithmetic of the report, with no I/O: easy to test on its own.</summary>
public sealed record DailyTotals(DateOnly Day, ImmutableSortedDictionary<string, long> ByProduct)
{
    /// <summary>Totals per product of the sales made on <paramref name="day"/>; sales of other days are ignored.</summary>
    public static DailyTotals Of(DateOnly day, IEnumerable<Sale> sales)
    {
        var totals = sales
            .Where(sale => sale.Day == day)
            .GroupBy(sale => sale.Product)
            .ToImmutableSortedDictionary(group => group.Key, group => group.Sum(sale => sale.Cents), StringComparer.Ordinal);
        return new DailyTotals(day, totals);
    }

    public long GrandTotal => ByProduct.Values.Sum();
}
