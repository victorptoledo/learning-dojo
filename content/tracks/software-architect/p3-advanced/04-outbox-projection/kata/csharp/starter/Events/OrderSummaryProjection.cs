namespace Dojo.Events;

/// <summary>A read model of open orders per customer, built from events, each applied once.</summary>
public sealed class OrderSummaryProjection
{
    public void Apply(Event @event)
    {
        throw new NotImplementedException("todo apply the event once");
    }

    public CustomerSummary Summary(string customerId) => throw new NotImplementedException("TODO: read the summary");
}
