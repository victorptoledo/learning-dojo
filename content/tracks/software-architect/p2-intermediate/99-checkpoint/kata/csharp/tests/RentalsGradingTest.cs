using Dojo.Legacy.Crm;
using Dojo.Rentals.Billing.Api;
using Dojo.Rentals.Billing.Internal;
using Dojo.Rentals.Booking.Acl;
using Dojo.Rentals.Booking.Domain;
using Dojo.Rentals;
using Xunit;

namespace Dojo.Tests;

public class RentalsGradingTest
{
    private readonly CrmClient crm = new();
    private readonly App rentals;

    public RentalsGradingTest()
    {
        foreach (var (id, name, status, limit, segment) in new[]
        {
            ("C-1", "LOVELACE, ADA", "A", "000050000", "01"),
            ("C-2", "HOPPER, GRACE BREWSTER", "A", "000100000", "02"),
            ("C-3", "BABBAGE, CHARLES", "S", "000100000", "01"),
            ("C-4", "TURING, ALAN", "X", "000100000", "01"),
            ("C-5", "KNUTH, DONALD", "P", "000100000", "01"),
        })
        {
            crm.Load(id, new Dictionary<string, string>
            {
                ["CUST_NM"] = name, ["STAT_CD"] = status, ["CRDT_LMT"] = limit, ["SEG"] = segment,
            });
        }

        rentals = App.Create(crm);
    }

    private sealed class FakeDirectory : ICustomerDirectory
    {
        public Customer Find(string customerId) => new(customerId, "Someone", Standing.Good, 1000, false);
    }

    private sealed class FakeBilling : IBilling
    {
        public List<ChargeRequest> Requests { get; } = [];

        public ChargeReceipt Charge(ChargeRequest request)
        {
            Requests.Add(request);
            return new ChargeReceipt("X-1", request.CustomerId, request.Reference, request.AmountCents);
        }

        public IReadOnlyList<ChargeReceipt> Charges() => [];
    }

    [Fact]
    public void TheAclTranslatesNamesStandingsLimitsAndSegments()
    {
        var directory = new CrmCustomerDirectory(crm);
        Assert.Equal(new Customer("C-1", "Ada Lovelace", Standing.Good, 50_000, false), directory.Find("C-1"));
        Assert.Equal(new Customer("C-2", "Grace Brewster Hopper", Standing.Good, 100_000, true), directory.Find("C-2"));
        Assert.Equal(Standing.Suspended, directory.Find("C-3")?.Standing);
        Assert.Equal(Standing.Closed, directory.Find("C-4")?.Standing);
        Assert.Null(directory.Find("C-9"));
    }

    [Fact]
    public void AnUnknownCrmStatusIsAnError() =>
        Assert.Throws<InvalidOperationException>(() => new CrmCustomerDirectory(crm).Find("C-5"));

    [Fact]
    public void ARetailBookingIsChargedInFull()
    {
        var booking = rentals.Booking.Book("B-1", "C-1", "VW Golf", 3, 5000);
        Assert.Equal(new Booking("B-1", "C-1", "VW Golf", 3, 15_000, "CH-1"), booking);
        Assert.Equal([new ChargeReceipt("CH-1", "C-1", "B-1", 15_000)], rentals.Billing.Charges());
    }

    [Fact]
    public void BusinessCustomersPayNinetyPercentRoundedDown() =>
        Assert.Equal(8999, rentals.Booking.Book("B-2", "C-2", "Van", 3, 3333).PriceCents);

    [Fact]
    public void TheCreditLimitIsCheckedAfterTheDiscount()
    {
        rentals.Booking.Book("B-3", "C-1", "Car", 10, 5000);
        Assert.Throws<BookingRefusedException>(() => rentals.Booking.Book("B-4", "C-1", "Car", 10, 5001));
        rentals.Booking.Book("B-5", "C-2", "Van", 10, 11_111);
        var refusal = Assert.Throws<BookingRefusedException>(() => rentals.Booking.Book("B-6", "C-2", "Van", 10, 11_112));
        Assert.Equal("over credit limit", refusal.Message);
        Assert.Equal(2, rentals.Billing.Charges().Count);
    }

    [Theory]
    [InlineData("C-3", "customer is suspended")]
    [InlineData("C-4", "customer is closed")]
    public void SuspendedAndClosedCustomersAreRefused(string customerId, string reason)
    {
        var refusal = Assert.Throws<BookingRefusedException>(() => rentals.Booking.Book("B-7", customerId, "Car", 1, 100));
        Assert.Equal(reason, refusal.Message);
        Assert.Empty(rentals.Billing.Charges());
    }

    [Fact]
    public void BadInputIsRejected()
    {
        var unknown = Assert.ThrowsAny<ArgumentException>(() => rentals.Booking.Book("B-9", "C-9", "Car", 1, 100));
        Assert.Equal("unknown customer C-9", unknown.Message);
        Assert.ThrowsAny<ArgumentException>(() => rentals.Booking.Book("B-9", "C-1", "Car", 0, 100));
        Assert.Empty(rentals.Billing.Charges());
    }

    [Fact]
    public void BookingWorksWithAnyDirectoryAndBilling()
    {
        var billing = new FakeBilling();
        var service = new BookingService(new FakeDirectory(), billing);
        Assert.Equal("X-1", service.Book("B-1", "Z-1", "Bike", 2, 300).ChargeId);
        Assert.Equal([new ChargeRequest("Z-1", "B-1", 600)], billing.Requests);
    }

    [Fact]
    public void BillingNumbersItsCharges()
    {
        var billing = new BillingService();
        Assert.Equal(new ChargeReceipt("CH-1", "a", "r1", 10), billing.Charge(new ChargeRequest("a", "r1", 10)));
        Assert.Equal(new ChargeReceipt("CH-2", "b", "r2", 20), billing.Charge(new ChargeRequest("b", "r2", 20)));
        Assert.Equal(["CH-1", "CH-2"], billing.Charges().Select(receipt => receipt.ChargeId));
    }
}
