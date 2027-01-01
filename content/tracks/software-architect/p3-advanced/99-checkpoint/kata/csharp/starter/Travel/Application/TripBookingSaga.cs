using Dojo.Travel.Adapters;
using Dojo.Travel.Domain;
using Dojo.Travel.Messaging;

namespace Dojo.Travel.Application;

/// <summary>Books a flight, a hotel and a car, one after the other.</summary>
public sealed class TripBookingSaga(InMemoryTrips trips, CommandBus bus)
{
    public void Start(string tripId, string traveller, params List<Leg> legs)
    {
        trips.Save(new Trip { Id = tripId, Traveller = traveller, Legs = legs });
        bus(new SupplierCommand(SupplierAction.Reserve, tripId, legs[0]));
    }

    public void Handle(SupplierReply reply)
    {
        var trip = trips.Find(reply.TripId);
        trip.Apply(reply);

        // When a supplier refuses, the trip is cancelled. What about the legs already reserved?
        if (trip.Status == TripStatus.Pending)
        {
            var next = trip.Legs[trip.Legs.IndexOf(reply.Leg) + 1];
            bus(new SupplierCommand(SupplierAction.Reserve, trip.Id, next));
        }
    }
}
