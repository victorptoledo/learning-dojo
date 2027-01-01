using Xunit;

namespace Dojo.Tests;

public class SchedulerGradingTests
{
    private static readonly Job[] Jobs = JobsOf("A 0 8, B 1 4, C 2 9, D 3 5");

    /// <summary>"A 0 8, B 1 4" is job A (arrival 0, burst 8) and job B (arrival 1, burst 4).</summary>
    private static Job[] JobsOf(string text) =>
        [.. text.Split(", ").Select(part => part.Split(' ')).Select(p => new Job(p[0], int.Parse(p[1]), int.Parse(p[2])))];

    /// <summary>A timeline in the same notation: name, start and end of each slice.</summary>
    private static string Show(IEnumerable<Slice> timeline) =>
        string.Join(", ", timeline.Select(slice => $"{slice.Name} {slice.Start} {slice.End}"));

    [Fact]
    public void Fcfs_of_the_example() => Assert.Equal("A 0 8, B 8 12, C 12 21, D 21 26", Show(Scheduler.Fcfs(Jobs)));

    [Fact]
    public void Fcfs_sorts_by_arrival_and_keeps_the_input_order_on_ties() =>
        Assert.Equal("x 0 2, y 2 4, late 5 6", Show(Scheduler.Fcfs(JobsOf("late 5 1, x 0 2, y 0 2"))));

    [Fact]
    public void Sjf_of_the_example() => Assert.Equal("A 0 8, B 8 12, D 12 17, C 17 26", Show(Scheduler.Sjf(Jobs)));

    [Fact]
    public void Sjf_breaks_ties_by_arrival_then_input_order() =>
        Assert.Equal(
            "long 0 10, q 10 12, r 12 14, p 14 16",
            Show(Scheduler.Sjf(JobsOf("long 0 10, p 3 2, q 1 2, r 1 2"))));

    [Fact]
    public void Srtf_preempts_when_a_shorter_job_arrives() =>
        Assert.Equal("A 0 1, B 1 5, D 5 10, A 10 17, C 17 26", Show(Scheduler.Srtf(Jobs)));

    [Fact]
    public void Srtf_does_not_preempt_for_an_equal_remaining_time() =>
        Assert.Equal("a 0 4, b 4 6", Show(Scheduler.Srtf(JobsOf("a 0 4, b 2 2"))));

    [Fact]
    public void RoundRobin_of_the_example() =>
        Assert.Equal(
            "A 0 3, B 3 6, C 6 9, D 9 12, A 12 15, B 15 16, C 16 19, D 19 21, A 21 23, C 23 26",
            Show(Scheduler.RoundRobin(Jobs, 3)));

    [Fact]
    public void RoundRobin_queues_new_arrivals_before_the_preempted_job() =>
        // b arrives exactly when a's quantum ends, so it runs before a continues
        Assert.Equal("a 0 2, b 2 4, a 4 6", Show(Scheduler.RoundRobin(JobsOf("a 0 4, b 2 2"), 2)));

    [Fact]
    public void RoundRobin_merges_a_job_that_keeps_the_cpu()
    {
        Assert.Equal("solo 0 7", Show(Scheduler.RoundRobin(JobsOf("solo 0 7"), 3)));
        Assert.Equal("a 0 2, b 2 8", Show(Scheduler.RoundRobin(JobsOf("a 0 2, b 0 6"), 2)));
    }

    [Fact]
    public void RoundRobin_charges_switches_between_different_jobs() =>
        Assert.Equal(
            "A 0 2, B 3 5, A 6 8, B 9 10, A 11 12",
            Show(Scheduler.RoundRobin(JobsOf("A 0 5, B 0 3"), 2, switchCost: 1)));

    [Fact]
    public void RoundRobin_has_no_switch_cost_after_idle_time() =>
        Assert.Equal("a 0 2, b 10 13", Show(Scheduler.RoundRobin(JobsOf("a 0 2, b 10 3"), 5, switchCost: 2)));

    [Fact]
    public void RoundRobin_arrivals_during_a_switch_join_the_queue() =>
        // a 0-2, switch 2-3 (c arrives at 3, after b was chosen), b 3-5, switch, c 6-7
        Assert.Equal("a 0 2, b 3 5, c 6 7", Show(Scheduler.RoundRobin(JobsOf("a 0 2, b 0 2, c 3 1"), 2, switchCost: 1)));

    [Fact]
    public void Every_policy_handles_idle_gaps()
    {
        var jobs = JobsOf("a 2 1, b 9 2");
        Assert.All(
            [Scheduler.Fcfs(jobs), Scheduler.Sjf(jobs), Scheduler.Srtf(jobs), Scheduler.RoundRobin(jobs, 4)],
            timeline => Assert.Equal("a 2 3, b 9 11", Show(timeline)));
    }

    [Fact]
    public void Metrics_of_the_example()
    {
        var m = Scheduler.Measure(Jobs, Scheduler.RoundRobin(Jobs, 3));
        Assert.Equal(new Dictionary<string, int> { ["A"] = 23, ["B"] = 15, ["C"] = 24, ["D"] = 18 }, m.Turnaround);
        Assert.Equal(new Dictionary<string, int> { ["A"] = 15, ["B"] = 11, ["C"] = 15, ["D"] = 13 }, m.Waiting);
        Assert.Equal(new Dictionary<string, int> { ["A"] = 0, ["B"] = 2, ["C"] = 4, ["D"] = 6 }, m.Response);
        var shortest = Scheduler.Measure(Jobs, Scheduler.Sjf(Jobs));
        Assert.Equal((14.25, 7.75), (shortest.AverageTurnaround, shortest.AverageWaiting));
    }

    [Fact]
    public void Measure_rejects_a_timeline_that_does_not_finish_a_job() =>
        Assert.ThrowsAny<ArgumentException>(() => Scheduler.Measure(Jobs, [new Slice("A", 0, 8)]));

    [Fact]
    public void Invalid_input_is_rejected()
    {
        Job[][] invalid = [[], JobsOf("a 0 0"), JobsOf("a -1 2"), JobsOf("a 0 1, a 1 1")];
        Assert.All(invalid, jobs =>
        {
            Assert.ThrowsAny<ArgumentException>(() => Scheduler.Fcfs(jobs));
            Assert.ThrowsAny<ArgumentException>(() => Scheduler.Sjf(jobs));
            Assert.ThrowsAny<ArgumentException>(() => Scheduler.Srtf(jobs));
            Assert.ThrowsAny<ArgumentException>(() => Scheduler.RoundRobin(jobs, 2));
        });
        Assert.ThrowsAny<ArgumentException>(() => Scheduler.RoundRobin(Jobs, 0));
        Assert.ThrowsAny<ArgumentException>(() => Scheduler.RoundRobin(Jobs, -1));
        Assert.ThrowsAny<ArgumentException>(() => Scheduler.RoundRobin(Jobs, 2, -1));
    }

    private static Job[] RandomJobs(Random random) =>
        [.. Enumerable.Range(0, random.Next(1, 10)).Select(i => new Job($"j{i}", random.Next(31), random.Next(1, 13)))];

    private static double Waiting(Job[] jobs, IReadOnlyList<Slice> timeline) =>
        Scheduler.Measure(jobs, timeline).AverageWaiting;

    [Fact]
    public void Random_workloads_give_valid_timelines()
    {
        var random = new Random(5);
        for (var round = 0; round < 300; round++)
        {
            var jobs = RandomJobs(random);
            var arrival = jobs.ToDictionary(job => job.Name, job => job.Arrival);
            IReadOnlyList<Slice>[] timelines =
            [
                Scheduler.Fcfs(jobs), Scheduler.Sjf(jobs), Scheduler.Srtf(jobs),
                Scheduler.RoundRobin(jobs, random.Next(1, 7), random.Next(3)),
            ];
            foreach (var timeline in timelines)
            {
                Assert.All(timeline, slice => Assert.True(slice.Start < slice.End && slice.Start >= arrival[slice.Name]));
                foreach (var (before, after) in timeline.Zip(timeline.Skip(1)))
                {
                    Assert.True(before.End <= after.Start, $"overlap: {before} {after}");
                    Assert.False(before.Name == after.Name && before.End == after.Start, $"unmerged: {before} {after}");
                }
                Scheduler.Measure(jobs, timeline);   // every job ran exactly its burst
            }
        }
    }

    [Fact]
    public void Srtf_has_the_lowest_average_waiting_time()
    {
        var random = new Random(6);
        for (var round = 0; round < 300; round++)
        {
            var jobs = RandomJobs(random);
            var best = Waiting(jobs, Scheduler.Srtf(jobs)) - 1e-9;
            Assert.True(best <= Waiting(jobs, Scheduler.Fcfs(jobs)));
            Assert.True(best <= Waiting(jobs, Scheduler.Sjf(jobs)));
            Assert.True(best <= Waiting(jobs, Scheduler.RoundRobin(jobs, 2)));
        }
    }

    [Fact]
    public void Sjf_beats_fcfs_when_everyone_arrives_together()
    {
        var random = new Random(9);
        for (var round = 0; round < 200; round++)
        {
            Job[] jobs = [.. RandomJobs(random).Select(job => job with { Arrival = 0 })];
            Assert.True(Waiting(jobs, Scheduler.Sjf(jobs)) <= Waiting(jobs, Scheduler.Fcfs(jobs)) + 1e-9);
        }
    }
}
