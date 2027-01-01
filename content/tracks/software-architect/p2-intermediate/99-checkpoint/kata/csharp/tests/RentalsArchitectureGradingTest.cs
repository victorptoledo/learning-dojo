using Xunit;

namespace Dojo.Tests;

public class RentalsArchitectureGradingTest
{
    private static IEnumerable<string> Uses(Func<string, bool> users, Func<string, bool> forbidden)
    {
        var graph = GradingGraph.Scan("Dojo.Rentals");
        Assert.True(graph.ContainsKey("Dojo.Rentals.Booking.Domain.BookingService"), "the scan found no rental types");
        return
            from entry in graph
            where users(entry.Key)
            from target in entry.Value
            where forbidden(target)
            select $"{entry.Key} -> {target}";
    }

    [Fact]
    public void Structure_OnlyTheAclAndTheRootUseTheLegacyCrm() => Assert.Empty(Uses(
        name => !name.StartsWith("Dojo.Rentals.Booking.Acl.") && name != "Dojo.Rentals.App",
        used => used.StartsWith("Dojo.Legacy.")));

    [Fact]
    public void Structure_TheBookingDomainKnowsNeitherTheAclNorBillingsInsides() => Assert.Empty(Uses(
        name => name.StartsWith("Dojo.Rentals.Booking.Domain."),
        used => used.StartsWith("Dojo.Rentals.Booking.Acl.")
            || (used.StartsWith("Dojo.Rentals.Billing.") && !used.StartsWith("Dojo.Rentals.Billing.Api."))));

    [Fact]
    public void Structure_BillingKnowsNothingOfBooking() => Assert.Empty(Uses(
        name => name.StartsWith("Dojo.Rentals.Billing."), used => used.StartsWith("Dojo.Rentals.Booking.")));
}
