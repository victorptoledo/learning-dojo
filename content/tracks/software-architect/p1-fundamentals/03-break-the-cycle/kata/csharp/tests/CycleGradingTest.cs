using Dojo.Shop.Billing;
using Xunit;

namespace Dojo.Tests;

public class CycleGradingTest
{
    private static readonly IReadOnlyDictionary<string, IReadOnlySet<string>> Namespaces =
        GradingGraph.NamespaceDependencies(GradingGraph.Scan("Dojo.Shop"));

    private sealed class Listener : IPaymentListener
    {
        public List<string> Told { get; } = [];

        public void InvoicePaid(string orderId) => Told.Add(orderId);
    }

    [Fact]
    public void Structure_BillingUsesNothingInOrders()
    {
        Assert.True(Namespaces.ContainsKey("Dojo.Shop.Billing"), "the scan found no billing types");
        Assert.DoesNotContain("Dojo.Shop.Orders", Namespaces["Dojo.Shop.Billing"]);
    }

    [Fact]
    public void OrdersStillUseBilling() =>
        Assert.Contains("Dojo.Shop.Billing", Namespaces["Dojo.Shop.Orders"]);

    [Fact]
    public void Structure_NoNamespaceReachesItself()
    {
        foreach (var start in Namespaces.Keys)
        {
            var seen = new HashSet<string>();
            var todo = new Stack<string>(Namespaces[start]);
            while (todo.TryPop(out var next))
            {
                Assert.True(next != start, $"namespace cycle through {start}");
                foreach (var used in seen.Add(next) ? Namespaces[next] : new HashSet<string>())
                {
                    todo.Push(used);
                }
            }
        }
    }

    [Fact]
    public void BillingWorksWithAnyListener()
    {
        var invoices = new InvoiceService();
        var listener = new Listener();
        var payments = new PaymentService(invoices, listener);
        invoices.Invoice(new InvoiceRequest("o-9", "bob", 1000));
        payments.RecordPayment("INV-1", 1200);
        Assert.Equal(["o-9"], listener.Told);
    }
}
