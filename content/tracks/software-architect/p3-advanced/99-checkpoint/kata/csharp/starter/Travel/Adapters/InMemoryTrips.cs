using Dojo.Travel.Domain;

namespace Dojo.Travel.Adapters;

public sealed class InMemoryTrips
{
    private readonly Dictionary<string, Trip> trips = [];

    public void Save(Trip trip) => trips[trip.Id] = trip;

    public Trip Find(string id) => trips[id];
}
