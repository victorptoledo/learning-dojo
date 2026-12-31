using Xunit;

namespace Dojo.Tests;

public class LoadSheddingQueueGradingTests
{
    private readonly FakeClock clock = new();

    private LoadSheddingQueue QueueOf(int capacity, int limit, double seconds = 5) =>
        new(capacity, limit, TimeSpan.FromSeconds(seconds), clock);

    private static List<string> Drain(LoadSheddingQueue queue)
    {
        var jobs = new List<string>();
        while (queue.Poll() is { } job)
        {
            jobs.Add(job);
        }
        return jobs;
    }

    [Fact]
    public void Each_priority_is_first_in_first_out_and_critical_goes_first()
    {
        var queue = QueueOf(10, 10);
        queue.Offer("s1", Priority.Sheddable);
        queue.Offer("c1", Priority.Critical);
        queue.Offer("s2", Priority.Sheddable);
        queue.Offer("c2", Priority.Critical);
        Assert.Equal(["c1", "c2", "s1", "s2"], Drain(queue));
        Assert.Null(queue.Poll());
    }

    [Fact]
    public void Sheddable_work_is_refused_past_its_limit_but_critical_work_is_not()
    {
        var queue = QueueOf(4, 2);
        Assert.True(queue.Offer("s1", Priority.Sheddable));
        Assert.True(queue.Offer("s2", Priority.Sheddable));
        Assert.False(queue.Offer("s3", Priority.Sheddable));
        Assert.True(queue.Offer("c1", Priority.Critical));
        Assert.True(queue.Offer("c2", Priority.Critical));
        Assert.Equal(4, queue.Count);
        Assert.False(queue.Offer("s4", Priority.Sheddable), "the limit counts jobs of any priority");
        Assert.Equal(new QueueStats(4, 2, 0, 0, 0), queue.Stats);
    }

    [Fact]
    public void A_critical_job_pushes_out_the_newest_sheddable_job()
    {
        var queue = QueueOf(3, 3);
        queue.Offer("s1", Priority.Sheddable);
        queue.Offer("s2", Priority.Sheddable);
        queue.Offer("s3", Priority.Sheddable);
        Assert.True(queue.Offer("c1", Priority.Critical));
        Assert.Equal(1, queue.Stats.Shed);
        Assert.Equal(["c1", "s1", "s2"], Drain(queue));
    }

    [Fact]
    public void A_queue_full_of_critical_work_rejects_more()
    {
        var queue = QueueOf(2, 1);
        Assert.True(queue.Offer("c1", Priority.Critical));
        Assert.True(queue.Offer("c2", Priority.Critical));
        Assert.False(queue.Offer("c3", Priority.Critical));
        Assert.Equal(new QueueStats(2, 1, 0, 0, 0), queue.Stats);
    }

    [Fact]
    public void Jobs_that_waited_too_long_are_dropped_not_served()
    {
        var queue = QueueOf(10, 10, 2);
        queue.Offer("old", Priority.Critical);
        clock.Advance(TimeSpan.FromMilliseconds(1500));
        queue.Offer("fresh", Priority.Critical);
        queue.Offer("fresh-s", Priority.Sheddable);
        clock.Advance(TimeSpan.FromMilliseconds(500));
        Assert.Equal("fresh", queue.Poll());
        Assert.Equal("fresh-s", queue.Poll());
        Assert.Equal(new QueueStats(3, 0, 0, 1, 2), queue.Stats);
    }

    [Fact]
    public void Expired_jobs_free_room_for_new_work()
    {
        var queue = QueueOf(2, 2, 1);
        queue.Offer("a", Priority.Critical);
        queue.Offer("b", Priority.Sheddable);
        Assert.False(queue.Offer("c", Priority.Sheddable));
        clock.Advance(TimeSpan.FromSeconds(1));
        Assert.True(queue.Offer("c", Priority.Sheddable));
        Assert.Equal(1, queue.Count);
        Assert.Equal(2, queue.Stats.Expired);
    }

    [Fact]
    public void A_zero_sheddable_limit_refuses_all_sheddable_work()
    {
        var queue = QueueOf(5, 0);
        Assert.False(queue.Offer("s", Priority.Sheddable));
        Assert.True(queue.Offer("c", Priority.Critical));
    }

    [Fact]
    public void Concurrent_offers_never_overfill_the_queue()
    {
        var queue = QueueOf(100, 50);
        var accepted = 0;
        Parallel.For(0, 1000, new ParallelOptions { MaxDegreeOfParallelism = 8 }, i =>
        {
            if (queue.Offer($"job-{i}", Priority.Critical))
            {
                Interlocked.Increment(ref accepted);
            }
        });
        Assert.Equal(100, accepted);
        Assert.Equal(new QueueStats(100, 900, 0, 0, 0), queue.Stats);
    }

    [Theory]
    [InlineData(0, 0, 1)]
    [InlineData(5, 6, 1)]
    [InlineData(5, -1, 1)]
    [InlineData(5, 2, 0)]
    public void Impossible_queues_are_refused(int capacity, int limit, double seconds)
    {
        Assert.ThrowsAny<ArgumentException>(() => QueueOf(capacity, limit, seconds));
    }
}
