using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class ArchitectureTest
{
    [Fact]
    public void Structure_BillingDoesNotUseOrders() => Assert.DoesNotContain(
        "Dojo.Shop.Orders",
        ClassGraph.NamespaceDependencies(ClassGraph.Scan("Dojo.Shop"))["Dojo.Shop.Billing"]);
}
