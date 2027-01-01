using System.Text.Json.Nodes;
using System.Text.Json;
using Xunit;

namespace Dojo.Tests;

/// <summary>Every test starts with an empty database and broker.</summary>
public sealed class OutboxGradingTest : IDisposable
{
    private static readonly DateTimeOffset Now = new(2026, 11, 14, 10, 0, 0, TimeSpan.Zero);

    private readonly Database db = new();
    private readonly FakeBroker broker = new();
    private readonly OutboxRelay relay;
    private readonly ShippingConsumer shipping;
    private readonly TestApi api;

    public OutboxGradingTest()
    {
        relay = new OutboxRelay(db, broker, new FixedClock());
        shipping = new ShippingConsumer(db);
        api = new TestApi(builder => OrdersApi.Build(builder, new OrderService(db)));
    }

    public void Dispose() => api.Dispose();

    private sealed class FixedClock : TimeProvider
    {
        public override DateTimeOffset GetUtcNow() => Now;
    }

    private Task<Answer> Post(string customer, long totalCents = 100) =>
        api.Send("POST", "/orders", JsonSerializer.Serialize(new { customer, totalCents }));

    private async Task<long> Place(string customer, long totalCents = 100)
    {
        var answer = await Post(customer, totalCents);
        Assert.Equal(201, answer.Status);
        return (long?)answer.Json["id"] ?? 0;
    }

    private Task<Tables> Read() => db.TransactionAsync(tables => tables);

    private IEnumerable<long?> PublishedOrders() =>
        broker.Published.Select(message => (long?)JsonNode.Parse(message.Payload)?["orderId"]);

    [Fact]
    public async Task PlacingAnOrderWritesAnOutboxEventAndPublishesNothingYet()
    {
        var id = await Place("ada", 500);
        var written = Assert.Single((await Read()).Events);
        Assert.Equal("OrderPlaced", written.Type);
        Assert.Equal($$"""{"orderId":{{id}},"customer":"ada","totalCents":500}""", written.Payload);
        Assert.Null(written.PublishedAt);
        Assert.Empty(broker.Published); // publishing is the relay's job, after the commit
    }

    [Fact]
    public async Task ThePayloadIsValidJsonForAnyCustomer()
    {
        await Place("Ada \"the first\"");
        var payload = Assert.Single((await Read()).Events).Payload;
        Assert.Equal("Ada \"the first\"", (string?)JsonNode.Parse(payload)?["customer"]);
    }

    [Fact]
    public async Task AFailedOrderLeavesNeitherTheOrderNorItsEvent()
    {
        var refused = await Post("blocked");
        Assert.Equal(
            (422, "orders from blocked are refused"), (refused.Status, (string?)refused.Json["detail"]));
        Assert.Empty((await Read()).Orders);
        Assert.Empty((await Read()).Events);
    }

    [Fact]
    public async Task OrdersAreValidated()
    {
        Assert.Equal(400, (await Post(" ")).Status);
        Assert.Equal(400, (await Post("ada", 0)).Status);
        Assert.Empty((await Read()).Orders);
    }

    [Fact]
    public async Task TheRelayPublishesPendingEventsInOrderAndMarksThem()
    {
        long?[] ids = [await Place("a"), await Place("b"), await Place("c")];
        Assert.Equal(new RelayResult(2, false), await relay.PublishPendingAsync(2));
        Assert.Equal(new RelayResult(1, false), await relay.PublishPendingAsync(10));
        Assert.Equal(new RelayResult(0, false), await relay.PublishPendingAsync(10));
        Assert.Equal(ids, PublishedOrders());
        var events = (await Read()).Events;
        Assert.All(events, saved => Assert.Equal(Now, saved.PublishedAt));
        Assert.Equal(events.Select(saved => saved.EventId), broker.Published.Select(message => message.EventId));
    }

    [Fact]
    public async Task ABrokerFailureStopsTheRunKeepsTheOrderAndRetriesLater()
    {
        long?[] ids = [await Place("x"), await Place("y")];
        broker.FailuresLeft = 1;
        Assert.Equal(new RelayResult(0, true), await relay.PublishPendingAsync(10));
        Assert.Equal(1, (await Read()).Events[0].Attempts);
        Assert.Empty(broker.Published); // the second event must not overtake the first
        Assert.Equal(new RelayResult(2, false), await relay.PublishPendingAsync(10));
        Assert.Equal(ids, PublishedOrders());
    }

    [Fact]
    public async Task AnEventThatKeepsFailingIsParkedAsDead()
    {
        await Place("poison");
        long? next = await Place("next");
        broker.FailuresLeft = OutboxEvent.MaxAttempts;
        for (var i = 0; i < OutboxEvent.MaxAttempts; i++)
        {
            Assert.True((await relay.PublishPendingAsync(10)).Failed);
        }

        Assert.Equal([true, false], (await Read()).Events.Select(saved => saved.IsDead));
        Assert.Equal(new RelayResult(1, false), await relay.PublishPendingAsync(10));
        Assert.Equal([next], PublishedOrders()); // the queue moves on past the dead event
    }

    [Fact]
    public async Task TheConsumerShipsEachOrderOnceEvenIfTheEventComesTwice()
    {
        var id = await Place("dup");
        await relay.PublishPendingAsync(10);
        var (eventId, type, payload) = Assert.Single(broker.Published);
        Assert.True(await shipping.HandleAsync(eventId, type, payload));
        Assert.False(await shipping.HandleAsync(eventId, type, payload));
        Assert.Equal([id], (await Read()).Shipments);
    }

    [Fact]
    public async Task OtherEventsAreIgnoredAndABadPayloadIsNotMarkedAsProcessed()
    {
        Assert.False(await shipping.HandleAsync("e-1", "OrderCancelled", """{"orderId":7}"""));
        await Assert.ThrowsAnyAsync<Exception>(async () => await shipping.HandleAsync("e-1", "OrderPlaced", "{}"));
        Assert.Empty((await Read()).Shipments);
        Assert.True(await shipping.HandleAsync("e-1", "OrderPlaced", """{"orderId":7}"""));
        Assert.Equal([7], (await Read()).Shipments);
    }

    [Fact]
    public async Task ConcurrentDuplicateDeliveriesStillShipOnce()
    {
        var processed = await Task.WhenAll(Enumerable.Range(0, 40).Select(_ =>
            Task.Run(() => shipping.HandleAsync("e-race", "OrderPlaced", """{"orderId":9}"""))));
        Assert.Equal(1, processed.Count(now => now));
        Assert.Equal([9], (await Read()).Shipments);
    }
}
