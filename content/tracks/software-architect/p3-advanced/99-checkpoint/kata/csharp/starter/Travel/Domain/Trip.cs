using Dojo.Travel.Messaging;

namespace Dojo.Travel.Domain;

/// <summary>A trip and its reservations. Anyone can change anything.</summary>
public class Trip
{
    public required string Id { get; set; }

    public required string Traveller { get; set; }

    public required List<Leg> Legs { get; set; }

    public Dictionary<Leg, string> Confirmations { get; set; } = [];

    public TripStatus Status { get; set; } = TripStatus.Pending;

    /// <summary>Records a supplier's reply straight on the trip.</summary>
    public void Apply(SupplierReply reply)
    {
        if (!reply.Reserved)
        {
            Status = TripStatus.Cancelled;
            return;
        }

        Confirmations[reply.Leg] = reply.Detail;
        if (Confirmations.Count == Legs.Count)
        {
            Status = TripStatus.Confirmed;
        }
    }
}
