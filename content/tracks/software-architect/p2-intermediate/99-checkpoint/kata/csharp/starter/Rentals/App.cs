using Dojo.Legacy.Crm;
using Dojo.Rentals.Billing.Internal;
using Dojo.Rentals.Booking.Domain;

namespace Dojo.Rentals;

/// <summary>The composition root.</summary>
public static class App
{
    public static BookingService Create(CrmClient crm) => new(crm, new Ledger());
}
