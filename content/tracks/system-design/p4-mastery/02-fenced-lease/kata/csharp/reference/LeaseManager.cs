namespace Dojo;

/// <summary>Hands out expiring leases with strictly increasing fencing tokens.</summary>
public sealed class LeaseManager
{
    private readonly TimeSpan leaseDuration;
    private readonly TimeProvider clock;
    private readonly Lock gate = new();
    private Lease? live;
    private long lastToken;

    public LeaseManager(TimeSpan leaseDuration, TimeProvider clock)
    {
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(leaseDuration, TimeSpan.Zero);
        this.leaseDuration = leaseDuration;
        this.clock = clock;
    }

    /// <summary>A new lease with the next token, or null while any lease is live.</summary>
    public Lease? TryAcquire(string owner)
    {
        lock (gate)
        {
            var now = clock.GetUtcNow();
            if (LiveAt(now) is not null)
            {
                return null;
            }
            live = new Lease(owner, ++lastToken, now + leaseDuration);
            return live;
        }
    }

    /// <summary>Extends the live lease and keeps its token.</summary>
    public Lease? Renew(Lease lease)
    {
        lock (gate)
        {
            var now = clock.GetUtcNow();
            if (!IsCurrent(lease, now))
            {
                return null;
            }
            live = lease with { ExpiresAt = now + leaseDuration };
            return live;
        }
    }

    /// <summary>Ends the live lease; false when the given one is not the live one.</summary>
    public bool Release(Lease lease)
    {
        lock (gate)
        {
            if (!IsCurrent(lease, clock.GetUtcNow()))
            {
                return false;
            }
            live = null;
            return true;
        }
    }

    /// <summary>The live lease, if any.</summary>
    public Lease? Current()
    {
        lock (gate)
        {
            return LiveAt(clock.GetUtcNow());
        }
    }

    /// <summary>True only for the live lease, and only until <paramref name="margin"/> before it expires.</summary>
    public bool IsSafeToAct(Lease lease, TimeSpan margin)
    {
        lock (gate)
        {
            var now = clock.GetUtcNow();
            return IsCurrent(lease, now) && now < live!.ExpiresAt - margin;
        }
    }

    private Lease? LiveAt(DateTimeOffset now) => now < live?.ExpiresAt ? live : null;

    private bool IsCurrent(Lease lease, DateTimeOffset now) => LiveAt(now)?.Token == lease.Token;
}
