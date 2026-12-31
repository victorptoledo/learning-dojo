namespace Dojo;

/// <summary>Hands out expiring leases with strictly increasing fencing tokens.</summary>
public sealed class LeaseManager
{
    public LeaseManager(TimeSpan leaseDuration, TimeProvider clock)
    {
        throw new NotImplementedException("todo lease manager");
    }

    /// <summary>A new lease with the next token, or null while any lease is live.</summary>
    public Lease? TryAcquire(string owner)
    {
        throw new NotImplementedException("todo try acquire");
    }

    /// <summary>Extends the live lease and keeps its token.</summary>
    public Lease? Renew(Lease lease)
    {
        throw new NotImplementedException("todo renew");
    }

    /// <summary>Ends the live lease; false when the given one is not the live one.</summary>
    public bool Release(Lease lease)
    {
        throw new NotImplementedException("todo release");
    }

    /// <summary>The live lease, if any.</summary>
    public Lease? Current()
    {
        throw new NotImplementedException("todo current");
    }

    /// <summary>True only for the live lease, and only until <paramref name="margin"/> before it expires.</summary>
    public bool IsSafeToAct(Lease lease, TimeSpan margin)
    {
        throw new NotImplementedException("todo is safe to act");
    }
}
