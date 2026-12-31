namespace Dojo.Orders;

/// <summary>An order. Everything is public; the rules are somewhere else.</summary>
public class Order
{
    public required string Id { get; set; }

    public required Customer Customer { get; set; }

    public required string Currency { get; set; }

    public string Status { get; set; } = "Draft";

    public List<OrderLine> Lines { get; set; } = [];

    public long TotalCents { get; set; }
}
