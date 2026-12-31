using Dojo.Shop.Infra;

namespace Dojo.Shop.Domain;

/// <summary>An order in the currency the customer pays in.</summary>
public sealed class Order
{
    public Order(string id, string currency, params IReadOnlyList<OrderLine> lines)
    {
        if (lines.Count == 0)
        {
            throw new ArgumentException("an order needs at least one line");
        }

        (Id, Currency, Lines) = (id, currency, [.. lines]);
    }

    public string Id { get; }

    public string Currency { get; }

    public IReadOnlyList<OrderLine> Lines { get; }

    public long TotalCents => Lines.Sum(line => line.TotalCents);

    /// <summary>The row the order table stores.</summary>
    public OrderRow ToRow(long totalEuroCents) => new(Id, Lines.Count, totalEuroCents);
}
