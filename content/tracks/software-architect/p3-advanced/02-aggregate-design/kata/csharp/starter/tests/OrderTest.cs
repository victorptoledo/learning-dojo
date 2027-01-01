using Dojo.Orders;
using Xunit;

namespace Dojo.Tests;

public class OrderTest
{
    [Fact]
    public void ASubmittedOrderRecordsAnEventAndAcceptsNoMoreLines()
    {
        var order = new Order(new OrderId("o-1"), new CustomerId("c-1"), "EUR");
        order.AddLine("pen", 2, new Money(150, "EUR"));
        order.AddLine("pen", 1, new Money(150, "EUR"));
        order.Submit();
        Assert.Equal(new Money(450, "EUR"), order.Total);
        Assert.Equal([new OrderSubmitted(new OrderId("o-1"), new CustomerId("c-1"), new Money(450, "EUR"))], order.PullEvents());
        Assert.Throws<InvalidOperationException>(() => order.AddLine("ink", 1, new Money(400, "EUR")));
    }
}
