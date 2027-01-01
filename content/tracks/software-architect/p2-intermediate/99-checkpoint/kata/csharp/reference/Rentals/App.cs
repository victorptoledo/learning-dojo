using Dojo.Legacy.Crm;
using Dojo.Rentals.Billing.Api;
using Dojo.Rentals.Billing.Internal;
using Dojo.Rentals.Booking.Acl;
using Dojo.Rentals.Booking.Domain;

namespace Dojo.Rentals;

/// <summary>The wired rental. Create is the composition root.</summary>
public sealed record App(BookingService Booking, IBilling Billing)
{
    public static App Create(CrmClient crm)
    {
        var billing = new BillingService();
        return new App(new BookingService(new CrmCustomerDirectory(crm), billing), billing);
    }
}
