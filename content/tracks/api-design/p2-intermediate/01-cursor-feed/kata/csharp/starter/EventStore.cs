namespace Dojo;

/// <summary>
/// The event log, in memory. Written for you. Seeded with 50 events (ids 1 to 50) of three types;
/// their times are shuffled and some are equal, as with events that arrive late.
/// </summary>
public sealed class EventStore
{
    private static readonly string[] Types = ["order.created", "order.paid", "order.shipped"];
    private static readonly DateTimeOffset SeedStart = new(2026, 5, 1, 8, 0, 0, TimeSpan.Zero);

    private readonly Lock gate = new();
    private readonly List<Event> events = [];

    public EventStore()
    {
        for (var i = 1; i <= 50; i++)
        {
            events.Add(new Event(i, Types[i % 3], $"order-{1000 + i}", SeedStart.AddMinutes(i * 7 % 50 / 2)));
        }
    }

    /// <summary>Every event, in insertion order. Ordering and paging are the API's job.</summary>
    public IReadOnlyList<Event> All()
    {
        lock (gate)
        {
            return [.. events];
        }
    }

    /// <summary>A new event that happens now: it is the newest of all.</summary>
    public Event Append(string type, string subject)
    {
        lock (gate)
        {
            var added = new Event(events.Count + 1, type, subject, DateTimeOffset.UtcNow);
            events.Add(added);
            return added;
        }
    }
}
