using Xunit;

namespace Dojo.Tests;

public class SchedulerTests
{
    private static readonly Job[] Jobs = [new("A", 0, 8), new("B", 1, 4), new("C", 2, 9), new("D", 3, 5)];

    [Fact]
    public void Fcfs_runs_jobs_in_arrival_order() =>
        Assert.Equal<Slice>(
            [new("A", 0, 8), new("B", 8, 12), new("C", 12, 21), new("D", 21, 26)],
            Scheduler.Fcfs(Jobs));

    [Fact]
    public void Fcfs_metrics()
    {
        var result = Scheduler.Measure(Jobs, Scheduler.Fcfs(Jobs));
        Assert.Equal(new Dictionary<string, int> { ["A"] = 8, ["B"] = 11, ["C"] = 19, ["D"] = 23 }, result.Turnaround);
        Assert.Equal(8.75, result.AverageWaiting);
    }
}
