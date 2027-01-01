using Dojo.Legacy.Crm;
using Dojo.Rentals.Billing.Internal;
using System.Globalization;

namespace Dojo.Rentals.Booking.Domain;

/// <summary>Takes bookings. It speaks the CRM's language and writes into billing's ledger.</summary>
public sealed class BookingService(CrmClient crm, Ledger ledger)
{
    public Booking Book(string bookingId, string customerId, string vehicle, int days, long dailyRateCents)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(days, 1);
        var record = crm.FetchCustomer(customerId) ?? throw new ArgumentException($"unknown customer {customerId}");
        if (record["STAT_CD"] == "S")
        {
            throw new BookingRefusedException("customer is suspended");
        }

        if (record["STAT_CD"] == "X")
        {
            throw new BookingRefusedException("customer is closed");
        }

        var price = days * dailyRateCents;
        if (record["SEG"] == "02")
        {
            price = price * 9 / 10;
        }

        if (price > long.Parse(record["CRDT_LMT"], CultureInfo.InvariantCulture))
        {
            throw new BookingRefusedException("over credit limit");
        }

        var chargeId = ledger.Post(customerId, bookingId, price);
        return new Booking(bookingId, customerId, vehicle, days, price, chargeId);
    }
}
