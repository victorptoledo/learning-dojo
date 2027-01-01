namespace Dojo;

/// <summary>An event waiting to be published, written together with the change it describes.</summary>
public sealed record OutboxEvent(long Id, string EventId, string Type, string Payload)
{
    public const int MaxAttempts = 3;

    public DateTimeOffset? PublishedAt { get; private init; }

    public int Attempts { get; private init; }

    /// <summary>Parked for a human after MaxAttempts failures.</summary>
    public bool IsDead => Attempts >= MaxAttempts;

    public OutboxEvent Published(DateTimeOffset at) => this with { PublishedAt = at };

    public OutboxEvent Failed() => this with { Attempts = Attempts + 1 };
}

/// <summary>One relay run: how many events went out, and whether the run stopped on a failure.</summary>
public sealed record RelayResult(int Published, bool Failed);
