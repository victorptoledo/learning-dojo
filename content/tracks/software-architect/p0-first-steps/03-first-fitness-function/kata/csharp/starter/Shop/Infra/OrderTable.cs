namespace Dojo.Shop.Infra;

/// <summary>The shape the order table stores. Do not change it.</summary>
public sealed record OrderRow(string Id, int LineCount, long TotalEuroCents);

/// <summary>An in-memory stand-in for the orders table. Do not change it.</summary>
public sealed class OrderTable
{
    private readonly List<OrderRow> rows = [];

    public void Insert(OrderRow row)
    {
        if (Find(row.Id) is not null)
        {
            throw new ArgumentException($"duplicate order {row.Id}");
        }

        rows.Add(row);
    }

    public OrderRow? Find(string id) => rows.Find(row => row.Id == id);

    public IReadOnlyList<OrderRow> All() => [.. rows];
}
