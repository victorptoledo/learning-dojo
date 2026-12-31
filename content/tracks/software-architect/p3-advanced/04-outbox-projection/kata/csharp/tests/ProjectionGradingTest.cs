using Dojo.Events;
using Xunit;

namespace Dojo.Tests;

public class ProjectionGradingTest
{
    private readonly OrderSummaryProjection projection = new();

    private sealed class RedeliveringBroker(OrderSummaryProjection projection) : IBroker
    {
        public void Publish(Event @event)
        {
            projection.Apply(@event);
            projection.Apply(@event);
        }
    }

    [Fact]
    public void AnUnknownCustomerHasNothingOpen() =>
        Assert.Equal(new CustomerSummary("nobody", 0, 0), projection.Summary("nobody"));

    [Fact]
    public void PlacedAndCancelledOrdersAreCounted()
    {
        projection.Apply(new Event("e1", EventType.OrderPlaced, "o-1", "ada", 100));
        projection.Apply(new Event("e2", EventType.OrderPlaced, "o-2", "ada", 250));
        projection.Apply(new Event("e3", EventType.OrderPlaced, "o-3", "bob", 900));
        projection.Apply(new Event("e4", EventType.OrderCancelled, "o-1", "ada", 100));
        Assert.Equal(new CustomerSummary("ada", 1, 250), projection.Summary("ada"));
        Assert.Equal(new CustomerSummary("bob", 1, 900), projection.Summary("bob"));
    }

    [Fact]
    public void ARedeliveredEventIsAppliedOnce()
    {
        var placed = new Event("e1", EventType.OrderPlaced, "o-1", "ada", 100);
        var cancelled = new Event("e2", EventType.OrderCancelled, "o-1", "ada", 100);
        projection.Apply(placed);
        projection.Apply(placed);
        Assert.Equal(new CustomerSummary("ada", 1, 100), projection.Summary("ada"));
        projection.Apply(cancelled);
        projection.Apply(cancelled);
        projection.Apply(placed);
        Assert.Equal(new CustomerSummary("ada", 0, 0), projection.Summary("ada"));
    }

    [Fact]
    public void TheReadModelSurvivesABrokerThatRedeliversEverything()
    {
        var db = new Database();
        var orders = new OrderService(db);
        var relay = new OutboxRelay(db, new RedeliveringBroker(projection));
        orders.Place("o-1", "ada", 100);
        orders.Place("o-2", "ada", 200);
        relay.Relay();
        orders.Cancel("o-2");
        relay.Relay();
        Assert.Equal(new CustomerSummary("ada", 1, 100), projection.Summary("ada"));
    }
}
