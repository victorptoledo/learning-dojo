using Dojo.Legacy.Crm;
using Dojo.Rentals.Booking.Acl;
using Dojo.Rentals.Booking.Domain;
using Dojo.Rentals;
using Xunit;

namespace Dojo.Tests;

public class RentalsTest
{
    private readonly CrmClient crm = new();

    public RentalsTest() => crm.Load("C-1", new Dictionary<string, string>
    {
        ["CUST_NM"] = "LOVELACE, ADA", ["STAT_CD"] = "A", ["CRDT_LMT"] = "000050000", ["SEG"] = "01",
    });

    [Fact]
    public void TheCrmRecordIsTranslated() => Assert.Equal(
        new Customer("C-1", "Ada Lovelace", Standing.Good, 50_000, false), new CrmCustomerDirectory(crm).Find("C-1"));

    [Fact]
    public void ABookingIsCharged()
    {
        var rentals = App.Create(crm);
        Assert.Equal(
            new Booking("B-1", "C-1", "VW Golf", 3, 15_000, "CH-1"), rentals.Booking.Book("B-1", "C-1", "VW Golf", 3, 5000));
        Assert.Single(rentals.Billing.Charges());
    }
}
