using Dojo.Travel.Domain;
using Dojo.Travel.Messaging;

namespace Dojo.Travel.Application;

/// <summary>
/// The orchestrator: reserves the legs one by one, and when a supplier refuses or the traveller
/// cancels, releases what was reserved, latest first. Replies arrive at least once.
/// </summary>
public sealed class TripBookingSaga(
    ITrips trips, CommandBus bus, Action<TripEvent> publish, DeadLetterChannel deadLetters)
{
    private readonly HashSet<string> processed = [];

    public TripId Start(string tripId, string traveller, params IEnumerable<Leg> legs)
    {
        var id = new TripId(tripId);
        if (trips.Find(id) is not null)
        {
            throw new ArgumentException($"trip exists: {tripId}");
        }

        var trip = new Trip(id, traveller, legs);
        trips.Save(trip);
        ReserveNext(trip);
        return id;
    }

    public void Cancel(string tripId, string reason) =>
        Cancel(trips.Find(new TripId(tripId)) ?? throw new ArgumentException($"unknown trip {tripId}"), reason);

    public void Handle(SupplierReply reply)
    {
        if (!processed.Add(reply.MessageId))
        {
            return;
        }

        switch (trips.Find(new TripId(reply.TripId)))
        {
            case null:
                deadLetters(reply, "unknown trip");
                break;
            case { Status: TripStatus.Pending } trip:
                OnPending(trip, reply);
                break;
            case { Status: TripStatus.Cancelled } trip:
                OnCancelled(trip, reply);
                break;
            default:
                deadLetters(reply, "trip is confirmed");
                break;
        }
    }

    private void OnPending(Trip trip, SupplierReply reply)
    {
        if (reply.Leg != trip.NextLeg)
        {
            deadLetters(reply, $"unexpected reply for {reply.Leg}");
        }
        else if (reply.Reserved)
        {
            trip.Reserved(reply.Leg, reply.Detail);
            trips.Save(trip);
            ReserveNext(trip);
            Publish(trip);
        }
        else
        {
            Cancel(trip, $"{reply.Leg} refused: {reply.Detail}");
        }
    }

    /// <summary>A reservation that arrives after the cancellation would be orphaned: release it.</summary>
    private void OnCancelled(Trip trip, SupplierReply reply)
    {
        if (reply.Reserved && trip.Confirmation(reply.Leg) is null)
        {
            bus(new SupplierCommand(SupplierAction.Release, trip.Id.Value, reply.Leg));
        }
    }

    private void Cancel(Trip trip, string reason)
    {
        var toRelease = trip.Cancel(reason);
        trips.Save(trip);
        foreach (var leg in toRelease)
        {
            bus(new SupplierCommand(SupplierAction.Release, trip.Id.Value, leg));
        }

        Publish(trip);
    }

    private void ReserveNext(Trip trip)
    {
        if (trip.NextLeg is { } leg)
        {
            bus(new SupplierCommand(SupplierAction.Reserve, trip.Id.Value, leg));
        }
    }

    private void Publish(Trip trip)
    {
        foreach (var happened in trip.PullEvents())
        {
            publish(happened);
        }
    }
}
