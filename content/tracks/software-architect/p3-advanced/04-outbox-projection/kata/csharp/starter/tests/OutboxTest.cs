using Dojo.Events;
using Xunit;

namespace Dojo.Tests;

public class OutboxTest
{
    /// <summary>Hands every event straight to a projection.</summary>
    private sealed class ForwardingBroker(OrderSummaryProjection projection) : IBroker
    {
        public List<Event> Published { get; } = [];

        public void Publish(Event @event)
        {
            Published.Add(@event);
            projection.Apply(@event);
        }
    }

    [Fact]
    public void APlacedOrderReachesTheReadModelThroughTheRelay()
    {
        var db = new Database();
        var projection = new OrderSummaryProjection();
        var broker = new ForwardingBroker(projection);
        new OrderService(db).Place("o-1", "ada", 2500);
        Assert.Empty(broker.Published);
        Assert.Equal(1, new OutboxRelay(db, broker).Relay());
        Assert.Equal(new CustomerSummary("ada", 1, 2500), projection.Summary("ada"));
    }
}
