namespace Dojo;

/// <summary>The availability of the accounts API over a sliding window, and its error budget.</summary>
public sealed class SloTracker(TimeProvider clock)
{
    /// <summary>This share of the requests in the window must be good.</summary>
    public const double Objective = 0.99;

    /// <summary>Page a human when the budget burns at least this many times faster than the SLO allows.</summary>
    public const double PageBurnRate = 14.4;

    public static readonly TimeSpan Window = TimeSpan.FromHours(1);

    private readonly Lock gate = new();
    private readonly Queue<(DateTimeOffset At, bool Good)> samples = new();

    /// <summary>One finished request: good unless the server failed it.</summary>
    public void Record(bool good)
    {
        lock (gate)
        {
            samples.Enqueue((clock.GetUtcNow(), good));
        }
    }

    /// <summary>What the requests in the window say.</summary>
    public SloReport Report()
    {
        lock (gate)
        {
            var cutoff = clock.GetUtcNow() - Window;
            while (samples.TryPeek(out var oldest) && oldest.At <= cutoff)
            {
                samples.Dequeue();
            }

            if (samples.Count == 0)
            {
                return new SloReport(0, 0, 1, 0, 1, Paging: false);
            }

            var total = samples.Count;
            var good = samples.Count(sample => sample.Good);
            var burnRate = (double)(total - good) / total / (1 - Objective);
            return new SloReport(total, good, (double)good / total, burnRate, 1 - burnRate, burnRate >= PageBurnRate);
        }
    }
}
