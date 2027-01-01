using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class ArchitectureTest
{
    /// <summary>The uses in the rentals from one namespace to another.</summary>
    private static IEnumerable<string> Uses(string user, string used) =>
        from entry in ClassGraph.Scan("Dojo.Rentals")
        where entry.Key.StartsWith(user)
        from target in entry.Value
        where target.StartsWith(used)
        select $"{entry.Key} -> {target}";

    [Fact]
    public void Structure_OnlyTheAntiCorruptionLayerSpeaksToTheCrm() =>
        Assert.Empty(Uses("Dojo.Rentals.Booking.Domain.", "Dojo.Legacy."));

    [Fact]
    public void Structure_BookingUsesOnlyBillingsApi() =>
        Assert.Empty(Uses("Dojo.Rentals.Booking.", "Dojo.Rentals.Billing.Internal."));
}
