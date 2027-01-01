using Dojo.Orders;
using System.Reflection;
using Xunit;

namespace Dojo.Tests;

public class AggregateStructureGradingTest
{
    [Fact]
    public void Structure_OrderIsAClosedRoot()
    {
        Assert.True(typeof(Order).IsSealed, "Order should be sealed");
        Assert.Empty(typeof(Order).GetProperties().Where(p => p.SetMethod is { IsPublic: true }).Select(p => p.Name));
        Assert.Empty(typeof(Order).GetFields().Select(field => field.Name));
    }

    [Fact]
    public void Structure_OrderReferencesTheCustomerById() => Assert.DoesNotContain(
        typeof(Customer),
        typeof(Order).GetFields(BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public).Select(f => f.FieldType));

    [Fact]
    public void Structure_LinesCannotBeUsedToChangeTheOrder()
    {
        var order = new Order(new OrderId("o-1"), new CustomerId("c-1"), "EUR");
        order.AddLine("pen", 1, new Money(100, "EUR"));
        if (order.Lines is IList<OrderLine> { IsReadOnly: false } lines)
        {
            lines[0] = new OrderLine("free", 1, new Money(0, "EUR"));
        }

        Assert.Equal([new OrderLine("pen", 1, new Money(100, "EUR"))], order.Lines);
    }

    [Fact]
    public void ValueObjectsValidateThemselves()
    {
        Assert.ThrowsAny<ArgumentException>(() => new Money(-1, "EUR"));
        Assert.ThrowsAny<ArgumentException>(() => new Money(1, "EURO"));
        Assert.ThrowsAny<ArgumentException>(() => new Money(1, "eur"));
        Assert.ThrowsAny<ArgumentException>(() => new OrderId(" "));
        Assert.ThrowsAny<ArgumentException>(() => new CustomerId(""));
        Assert.ThrowsAny<ArgumentException>(() => new Money(1, "EUR") + new Money(1, "USD"));
        Assert.ThrowsAny<ArgumentException>(() => new Order(new OrderId("o-1"), new CustomerId("c-1"), "euros"));
    }

    [Fact]
    public void ValueObjectsAreEqualByValue()
    {
        Assert.Equal(new Money(7, "EUR"), new Money(3, "EUR") + new Money(4, "EUR"));
        Assert.Equal(new Money(12, "EUR"), new Money(3, "EUR") * 4);
        Assert.Equal(new Money(0, "BRL"), Money.Zero("BRL"));
        Assert.Equal(new OrderId("a"), new OrderId("a"));
    }
}
