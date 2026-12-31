using Dojo.Shop.Billing;
using Dojo.Shop.Orders;
using Dojo.Shop;
using Xunit;

namespace Dojo.Tests;

public class BillingGradingTest
{
    private static readonly OrderLine Pen = new("pen", 1, 500);

    private readonly App shop = App.Create();

    [Fact]
    public void InvoicesAreNumberedAndTaxedHalfUp()
    {
        var invoices = new InvoiceService();
        Assert.Equal(new Invoice("INV-1", "a", "x", 1002, 200), invoices.Invoice(new InvoiceRequest("a", "x", 1002)));
        Assert.Equal(new Invoice("INV-2", "b", "y", 1003, 201), invoices.Invoice(new InvoiceRequest("b", "y", 1003)));
        Assert.Equal(new Invoice("INV-3", "c", "z", 1, 0), invoices.Invoice(new InvoiceRequest("c", "z", 1)));
        Assert.Equal(3, invoices.All().Count);
    }

    [Fact]
    public void PlacingAnOrderInvoicesTheSumOfItsLines()
    {
        var order = shop.Orders.Place("o-1", "ada", new OrderLine("pen", 3, 150), new OrderLine("ink", 2, 275));
        Assert.Equal((OrderStatus.Invoiced, "INV-1"), (order.Status, order.InvoiceId));
        Assert.Equal([new Invoice("INV-1", "o-1", "ada", 1000, 200)], shop.Invoices.All());
    }

    [Fact]
    public void AFullPaymentMarksItsOwnOrderPaid()
    {
        var first = shop.Orders.Place("o-1", "ada", Pen);
        var second = shop.Orders.Place("o-2", "bob", new OrderLine("map", 1, 800));
        shop.Payments.RecordPayment("INV-2", 960);
        Assert.Equal(OrderStatus.Invoiced, first.Status);
        Assert.Equal(OrderStatus.Paid, second.Status);
        Assert.Same(second, shop.OrderRepository.Get("o-2"));
    }

    [Fact]
    public void AWrongAmountIsRejectedAndChangesNothing()
    {
        var order = shop.Orders.Place("o-1", "ada", Pen);
        Assert.ThrowsAny<ArgumentException>(() => shop.Payments.RecordPayment("INV-1", 500));
        Assert.Equal(OrderStatus.Invoiced, order.Status);
        shop.Payments.RecordPayment("INV-1", 600);
        Assert.Equal(OrderStatus.Paid, order.Status);
    }

    [Fact]
    public void UnknownAndRepeatedPaymentsAreRejected()
    {
        shop.Orders.Place("o-1", "ada", Pen);
        Assert.ThrowsAny<ArgumentException>(() => shop.Payments.RecordPayment("INV-9", 600));
        shop.Payments.RecordPayment("INV-1", 600);
        Assert.Throws<InvalidOperationException>(() => shop.Payments.RecordPayment("INV-1", 600));
    }

    [Fact]
    public void ADuplicateOrderIsRejectedBeforeInvoicing()
    {
        shop.Orders.Place("o-1", "ada", Pen);
        Assert.ThrowsAny<ArgumentException>(() => shop.Orders.Place("o-1", "ada", Pen));
        Assert.Single(shop.Invoices.All());
    }
}
