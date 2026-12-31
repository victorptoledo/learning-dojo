using Dojo.Shop.Billing;
using Dojo.Shop.Orders;
using Dojo.Shop;
using Xunit;

namespace Dojo.Tests;

public class ShopTest
{
    [Fact]
    public void AnOrderIsInvoicedAndThenPaid()
    {
        var shop = App.Create();
        var order = shop.Orders.Place("o-1", "ada", new OrderLine("book", 2, 1000));
        Assert.Equal("INV-1", order.InvoiceId);
        Assert.Equal(new Invoice("INV-1", "o-1", "ada", 2000, 400), shop.Invoices.Find("INV-1"));
        Assert.Equal(OrderStatus.Invoiced, order.Status);
        shop.Payments.RecordPayment("INV-1", 2400);
        Assert.Equal(OrderStatus.Paid, order.Status);
    }
}
