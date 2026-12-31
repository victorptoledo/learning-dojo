using Dojo.Rentals.Billing.Api;

namespace Dojo.Rentals.Booking.Domain;

/// <summary>Takes bookings, in booking's own language.</summary>
public sealed class BookingService(ICustomerDirectory customers, IBilling billing)
{
    public Booking Book(string bookingId, string customerId, string vehicle, int days, long dailyRateCents)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(days, 1);
        var customer = customers.Find(customerId) ?? throw new ArgumentException($"unknown customer {customerId}");
        if (customer.Standing != Standing.Good)
        {
            throw new BookingRefusedException($"customer is {customer.Standing.ToString().ToLowerInvariant()}");
        }

        var price = days * dailyRateCents;
        if (customer.Business)
        {
            price = price * 9 / 10;
        }

        if (price > customer.CreditLimitCents)
        {
            throw new BookingRefusedException("over credit limit");
        }

        var receipt = billing.Charge(new ChargeRequest(customerId, bookingId, price));
        return new Booking(bookingId, customerId, vehicle, days, price, receipt.ChargeId);
    }
}
