using Dojo.Travel.Domain;

namespace Dojo.Travel.Adapters;

public sealed class InMemoryTrips : ITrips
{
    private readonly Dictionary<TripId, Trip> trips = [];

    public void Save(Trip trip) => trips[trip.Id] = trip;

    public Trip? Find(TripId id) => trips.GetValueOrDefault(id);
}
