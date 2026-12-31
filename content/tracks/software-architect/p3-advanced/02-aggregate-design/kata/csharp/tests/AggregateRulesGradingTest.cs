using Dojo.Orders;
using Xunit;

namespace Dojo.Tests;

public class AggregateRulesGradingTest
{
    private readonly Order order = new(new OrderId("o-1"), new CustomerId("c-1"), "EUR");

    private static Money Eur(long cents) => new(cents, "EUR");

    private static void AssertRefused<T>(string message, Action command) where T : Exception =>
        Assert.Equal(message, Assert.ThrowsAny<T>(command).Message);

    [Fact]
    public void AnEmptyDraftTotalsZero()
    {
        Assert.Equal(Eur(0), order.Total);
        Assert.Equal(OrderStatus.Draft, order.Status);
        Assert.Empty(order.PullEvents());
    }

    [Fact]
    public void TheSameSkuAddsUpAtTheSamePriceOnly()
    {
        order.AddLine("pen", 2, Eur(150));
        order.AddLine("pen", 3, Eur(150));
        AssertRefused<ArgumentException>("price changed for pen", () => order.AddLine("pen", 1, Eur(160)));
        Assert.Equal([new OrderLine("pen", 5, Eur(150))], order.Lines);
    }

    [Fact]
    public void BadLinesAreRefused()
    {
        Assert.ThrowsAny<ArgumentException>(() => order.AddLine("pen", 0, Eur(150)));
        Assert.ThrowsAny<ArgumentException>(() => order.AddLine("pen", 1, new Money(150, "USD")));
        Assert.Empty(order.Lines);
    }

    [Fact]
    public void AtMostTenSkus()
    {
        foreach (var i in Enumerable.Range(0, 10))
        {
            order.AddLine($"sku-{i}", 1, Eur(100));
        }

        AssertRefused<InvalidOperationException>(
            "an order has at most 10 lines", () => order.AddLine("sku-10", 1, Eur(100)));
        order.AddLine("sku-3", 1, Eur(100));
        Assert.Equal(10, order.Lines.Count);
        Assert.Equal(Eur(1100), order.Total);
    }

    [Fact]
    public void TheTotalLimitIsKeptAndARefusalChangesNothing()
    {
        order.AddLine("car", 1, Eur(999_000));
        order.AddLine("pen", 10, Eur(100));
        var before = order.Lines;
        AssertRefused<InvalidOperationException>("order total above limit", () => order.AddLine("pen", 1, Eur(100)));
        AssertRefused<InvalidOperationException>("order total above limit", () => order.AddLine("ink", 1, Eur(1)));
        Assert.Equal(before, order.Lines);
        Assert.Equal(Eur(1_000_000), order.Total);
    }

    [Fact]
    public void RemovingLines()
    {
        order.AddLine("pen", 1, Eur(100));
        order.AddLine("ink", 1, Eur(300));
        order.RemoveLine("pen");
        Assert.Equal([new OrderLine("ink", 1, Eur(300))], order.Lines);
        Assert.ThrowsAny<ArgumentException>(() => order.RemoveLine("pen"));
    }

    [Fact]
    public void SubmittingRecordsTheTotalAndFreezesTheOrder()
    {
        AssertRefused<InvalidOperationException>("an empty order cannot be submitted", order.Submit);
        order.AddLine("pen", 2, Eur(100));
        order.Submit();
        Assert.Equal([new OrderSubmitted(new OrderId("o-1"), new CustomerId("c-1"), Eur(200))], order.PullEvents());
        Assert.Empty(order.PullEvents());
        Assert.Throws<InvalidOperationException>(() => order.AddLine("ink", 1, Eur(1)));
        Assert.Throws<InvalidOperationException>(() => order.RemoveLine("pen"));
        Assert.Throws<InvalidOperationException>(order.Submit);
        Assert.Equal([new OrderLine("pen", 2, Eur(100))], order.Lines);
        Assert.Equal(OrderStatus.Submitted, order.Status);
    }

    [Fact]
    public void CancellingOnceFromDraftOrSubmitted()
    {
        order.AddLine("pen", 1, Eur(100));
        order.Submit();
        order.Cancel("changed my mind");
        Assert.Equal(OrderStatus.Cancelled, order.Status);
        DomainEvent[] expected =
        [
            new OrderSubmitted(new OrderId("o-1"), new CustomerId("c-1"), Eur(100)),
            new OrderCancelled(new OrderId("o-1"), "changed my mind"),
        ];
        Assert.Equal(expected, order.PullEvents());
        Assert.Throws<InvalidOperationException>(() => order.Cancel("again"));
        Assert.Empty(order.PullEvents());
        var draft = new Order(new OrderId("o-2"), new CustomerId("c-1"), "EUR");
        draft.Cancel("never mind");
        Assert.Equal(OrderStatus.Cancelled, draft.Status);
    }

    [Fact]
    public void TheServiceLoadsCallsSavesAndPublishes()
    {
        var orders = new OrderRepository();
        var published = new List<DomainEvent>();
        var service = new OrderService(orders, published.Add);
        var id = service.Create("o-9", "c-7", "EUR");
        service.AddLine(id, "pen", 3, Eur(100));
        service.Submit(id);
        service.Cancel(id, "late");
        DomainEvent[] expected =
        [
            new OrderSubmitted(new OrderId("o-9"), new CustomerId("c-7"), Eur(300)),
            new OrderCancelled(new OrderId("o-9"), "late"),
        ];
        Assert.Equal(expected, published);
        Assert.Equal(OrderStatus.Cancelled, orders.Find(id)?.Status);
        Assert.ThrowsAny<ArgumentException>(() => service.Submit(new OrderId("nope")));
    }
}
