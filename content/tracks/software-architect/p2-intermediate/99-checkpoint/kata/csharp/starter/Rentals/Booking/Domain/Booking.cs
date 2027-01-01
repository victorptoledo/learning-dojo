namespace Dojo.Rentals.Booking.Domain;

/// <summary>Do not change it.</summary>
public sealed record Booking(
    string BookingId, string CustomerId, string Vehicle, int Days, long PriceCents, string ChargeId);

/// <summary>The customer may not make this booking. The message says why.</summary>
public sealed class BookingRefusedException(string message) : Exception(message);
