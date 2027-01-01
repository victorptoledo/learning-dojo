namespace Dojo.Travel.Domain;

/// <summary>The repository port: one per aggregate.</summary>
public interface ITrips
{
    void Save(Trip trip);

    Trip? Find(TripId id);
}
