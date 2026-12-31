namespace Dojo.Events;

/// <summary>A read model of open orders per customer, built from events, each applied once.</summary>
public sealed class OrderSummaryProjection
{
    private readonly HashSet<string> applied = [];
    private readonly Dictionary<string, CustomerSummary> summaries = [];

    public void Apply(Event @event)
    {
        if (!applied.Add(@event.Id))
        {
            return;
        }

        var sign = @event.Type == EventType.OrderPlaced ? 1 : -1;
        var old = Summary(@event.CustomerId);
        summaries[@event.CustomerId] = old with
        {
            OpenOrders = old.OpenOrders + sign,
            OpenAmountCents = old.OpenAmountCents + (sign * @event.AmountCents),
        };
    }

    public CustomerSummary Summary(string customerId) =>
        summaries.GetValueOrDefault(customerId) ?? new CustomerSummary(customerId, 0, 0);
}
