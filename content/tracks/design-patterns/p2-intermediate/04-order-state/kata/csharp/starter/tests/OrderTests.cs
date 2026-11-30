using Xunit;

namespace Dojo.Tests;

/// <summary>
/// Characterisation tests: they pin today's behaviour, so they pass before and after the
/// refactoring. Keep them green while you move the code.
/// </summary>
public class OrderTests
{
    [Fact]
    public void The_happy_path_goes_from_created_to_delivered()
    {
        var order = new Order("o-1", 1250);
        Assert.Equal("o-1: created", order.Describe());
        order.Pay();
        Assert.Equal("o-1: paid 12.50", order.Describe());
        order.Ship("TRK-9");
        Assert.Equal("SHIPPED", order.Status);
        order.Deliver();
        Assert.Equal("o-1: delivered with TRK-9", order.Describe());
    }

    [Fact]
    public void Cancelling_a_paid_order_refunds_it()
    {
        var order = new Order("o-2", 990);
        order.Pay();
        order.Cancel("changed my mind");
        Assert.Equal("o-2: cancelled (changed my mind), refunded 9.90", order.Describe());
    }

    [Fact]
    public void Illegal_transitions_are_refused()
    {
        var order = new Order("o-3", 100);
        var error = Assert.Throws<InvalidOperationException>(() => order.Ship("TRK"));
        Assert.Equal("cannot ship an order that is created", error.Message);
    }
}
