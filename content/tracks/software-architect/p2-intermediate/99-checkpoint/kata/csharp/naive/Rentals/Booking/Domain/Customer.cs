using Dojo.Legacy.Crm;

namespace Dojo.Rentals.Booking.Domain;

public enum Standing
{
    Good,
    Suspended,
    Closed,
}

/// <summary>A customer in booking's own words.</summary>
public sealed record Customer(string Id, string DisplayName, Standing Standing, long CreditLimitCents, bool Business)
{
    public static bool IsKnown(CrmClient crm, string customerId) => crm.FetchCustomer(customerId) is not null;
}
