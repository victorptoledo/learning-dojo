namespace Dojo;

/// <summary>A job: when it arrives and how much CPU time it needs.</summary>
public sealed record Job(string Name, int Arrival, int Burst);

/// <summary>A stretch of time during which one job ran.</summary>
public sealed record Slice(string Name, int Start, int End);

/// <summary>What every job experienced, by job name.</summary>
public sealed record Metrics(
    IReadOnlyDictionary<string, int> Turnaround,
    IReadOnlyDictionary<string, int> Waiting,
    IReadOnlyDictionary<string, int> Response)
{
    public double AverageTurnaround => Turnaround.Values.Average();

    public double AverageWaiting => Waiting.Values.Average();

    public double AverageResponse => Response.Values.Average();
}
