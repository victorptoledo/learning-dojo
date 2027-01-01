namespace Dojo.Travel.Domain;

/// <summary>The aggregate root: a trip owns its reservations and decides what must be released.</summary>
public sealed class Trip
{
    private readonly Leg[] legs;
    private readonly Dictionary<Leg, string> confirmations = [];
    private readonly List<TripEvent> events = [];

    public Trip(TripId id, string traveller, params IEnumerable<Leg> legs)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(traveller);
        this.legs = [.. legs];
        if (this.legs.Length == 0 || this.legs.Distinct().Count() != this.legs.Length)
        {
            throw new ArgumentException("a trip needs at least one leg, and each leg at most once");
        }

        (Id, Traveller) = (id, traveller);
    }

    public TripId Id { get; }

    public string Traveller { get; }

    public TripStatus Status { get; private set; } = TripStatus.Pending;

    public IReadOnlyList<Leg> Legs => [.. legs];

    /// <summary>The leg to reserve next, while the trip is pending.</summary>
    public Leg? NextLeg =>
        Status == TripStatus.Pending ? legs.First(leg => !confirmations.ContainsKey(leg)) : null;

    public string? Confirmation(Leg leg) => confirmations.GetValueOrDefault(leg);

    public void Reserved(Leg leg, string confirmation)
    {
        RequirePending();
        if (leg != NextLeg)
        {
            throw new InvalidOperationException($"expected {NextLeg}, got {leg}");
        }

        ArgumentException.ThrowIfNullOrWhiteSpace(confirmation);
        confirmations.Add(leg, confirmation);
        if (confirmations.Count == legs.Length)
        {
            Status = TripStatus.Confirmed;
            events.Add(new TripConfirmed(Id));
        }
    }

    /// <summary>Cancels the trip and returns the legs to release, the latest reservation first.</summary>
    public IReadOnlyList<Leg> Cancel(string reason)
    {
        RequirePending();
        ArgumentException.ThrowIfNullOrWhiteSpace(reason);
        Status = TripStatus.Cancelled;
        events.Add(new TripCancelled(Id, reason));
        return [.. legs.Where(confirmations.ContainsKey).Reverse()];
    }

    public IReadOnlyList<TripEvent> PullEvents()
    {
        TripEvent[] pulled = [.. events];
        events.Clear();
        return pulled;
    }

    private void RequirePending()
    {
        if (Status != TripStatus.Pending)
        {
            throw new InvalidOperationException($"trip is {Status}");
        }
    }
}
