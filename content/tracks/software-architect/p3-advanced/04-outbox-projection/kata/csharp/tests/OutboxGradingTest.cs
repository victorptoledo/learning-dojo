using Dojo.Events;
using Xunit;

namespace Dojo.Tests;

public class OutboxGradingTest
{
    /// <summary>A broker the test can take down.</summary>
    private sealed class FakeBroker : IBroker
    {
        public List<Event> Received { get; } = [];

        public int FailsAfter { get; set; } = int.MaxValue;

        public void Publish(Event @event)
        {
            if (Received.Count >= FailsAfter)
            {
                throw new IOException("broker down");
            }

            Received.Add(@event);
        }
    }

    private readonly Database db = new();
    private readonly FakeBroker broker = new();
    private readonly OrderService orders;
    private readonly OutboxRelay relay;

    public OutboxGradingTest() => (orders, relay) = (new OrderService(db), new OutboxRelay(db, broker));

    private static Event Placed(string order, string customer, long cents) =>
        new($"evt-{order}-placed", EventType.OrderPlaced, order, customer, cents);

    [Fact]
    public void APlacedOrderWritesTheRowAndTheMessageTogether()
    {
        orders.Place("o-1", "ada", 2500);
        Assert.Equal(new OrderRow("o-1", "ada", 2500, OrderStatus.Placed), db.Orders["o-1"]);
        Assert.Equal([new OutboxMessage(Placed("o-1", "ada", 2500), Sent: false)], db.Outbox);
        Assert.Empty(broker.Received);
    }

    [Fact]
    public void RefusedOrdersWriteNothing()
    {
        Assert.ThrowsAny<ArgumentException>(() => orders.Place("o-1", "ada", 0));
        Assert.Empty(db.Orders);
        Assert.Empty(db.Outbox);
        orders.Place("o-2", "ada", 100);
        Assert.ThrowsAny<ArgumentException>(() => orders.Place("o-2", "bob", 100));
        Assert.Equal(1, relay.Relay());
        Assert.Equal([Placed("o-2", "ada", 100)], broker.Received);
    }

    [Fact]
    public void CancellingWritesTheStatusAndTheMessageTogether()
    {
        orders.Place("o-1", "ada", 2500);
        orders.Cancel("o-1");
        Assert.Equal(OrderStatus.Cancelled, db.Orders["o-1"].Status);
        Assert.Equal(
            new OutboxMessage(new Event("evt-o-1-cancelled", EventType.OrderCancelled, "o-1", "ada", 2500)), db.Outbox[1]);
        Assert.Throws<InvalidOperationException>(() => orders.Cancel("o-1"));
        Assert.ThrowsAny<ArgumentException>(() => orders.Cancel("o-9"));
        Assert.Equal(2, db.Outbox.Count);
    }

    [Fact]
    public void TheRelayPublishesInOrderAndMarksMessagesSent()
    {
        orders.Place("o-1", "ada", 100);
        orders.Place("o-2", "bob", 200);
        Assert.Equal(2, relay.Relay());
        Assert.Equal([Placed("o-1", "ada", 100), Placed("o-2", "bob", 200)], broker.Received);
        Assert.All(db.Outbox, message => Assert.True(message.Sent));
        Assert.Equal(0, relay.Relay());
        Assert.Equal(2, broker.Received.Count);
    }

    [Fact]
    public void ABrokerThatFailsHalfWayIsResumedLater()
    {
        orders.Place("o-1", "ada", 100);
        orders.Place("o-2", "bob", 200);
        orders.Place("o-3", "cy", 300);
        broker.FailsAfter = 1;
        Assert.Equal(1, relay.Relay());
        Assert.Equal([true, false, false], db.Outbox.Select(message => message.Sent));
        broker.FailsAfter = int.MaxValue;
        orders.Place("o-4", "dee", 400);
        Assert.Equal(3, relay.Relay());
        Assert.Equal(["o-1", "o-2", "o-3", "o-4"], broker.Received.Select(received => received.OrderId));
    }
}
