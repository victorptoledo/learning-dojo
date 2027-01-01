namespace Dojo.Travel.Domain;

/// <summary>What happened to a trip, for whoever listens.</summary>
public abstract record TripEvent(TripId TripId);

public sealed record TripConfirmed(TripId TripId) : TripEvent(TripId);

public sealed record TripCancelled(TripId TripId, string Reason) : TripEvent(TripId);
