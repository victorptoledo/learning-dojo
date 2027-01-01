namespace Dojo;

/// <summary>The availability of the accounts API over a sliding window, and its error budget.</summary>
public sealed class SloTracker(TimeProvider clock)
{
    /// <summary>This share of the requests in the window must be good.</summary>
    public const double Objective = 0.99;

    /// <summary>Page a human when the budget burns at least this many times faster than the SLO allows.</summary>
    public const double PageBurnRate = 14.4;

    public static readonly TimeSpan Window = TimeSpan.FromHours(1);

    private readonly TimeProvider clock = clock;

    /// <summary>One finished request: good unless the server failed it.</summary>
    public void Record(bool good) =>
        throw new NotImplementedException("todo remember the request and its time");

    /// <summary>What the requests in the window say.</summary>
    public SloReport Report() =>
        throw new NotImplementedException("todo look at the requests in the window");
}
