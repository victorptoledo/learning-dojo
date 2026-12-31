namespace Dojo.Rentals.Booking.Domain;

public enum Standing
{
    Good,
    Suspended,
    Closed,
}

/// <summary>A customer in booking's own words.</summary>
public sealed record Customer(string Id, string DisplayName, Standing Standing, long CreditLimitCents, bool Business);
