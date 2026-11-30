namespace Dojo;

/// <summary>
/// Stands in for the shop's sales database. In real life this would run a query; here it
/// returns a fixed list. Leave the data as it is.
/// </summary>
public class SaleArchive : ISaleSource
{
    public IReadOnlyList<Sale> All()
    {
        var today = DateOnly.FromDateTime(DateTime.Now);
        return
        [
            new Sale("coffee", today, 350),
            new Sale("croissant", today, 280),
            new Sale("coffee", today, 350),
            new Sale("tea", today.AddDays(-1), 300),
        ];
    }

    public IReadOnlyList<Sale> SalesOn(DateOnly day) => [.. All().Where(sale => sale.Day == day)];
}
