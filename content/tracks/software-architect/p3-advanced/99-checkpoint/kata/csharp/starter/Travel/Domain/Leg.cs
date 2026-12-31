namespace Dojo.Travel.Domain;

/// <summary>One part of a trip, booked with its own supplier. Do not change it.</summary>
public enum Leg
{
    Flight,
    Hotel,
    Car,
}

/// <summary>Do not change it.</summary>
public enum TripStatus
{
    Pending,
    Confirmed,
    Cancelled,
}
