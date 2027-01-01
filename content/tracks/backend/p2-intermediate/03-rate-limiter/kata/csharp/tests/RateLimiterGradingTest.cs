using Xunit;

namespace Dojo.Tests;

public class RateLimiterGradingTest
{
    private static readonly TimeSpan Second = TimeSpan.FromSeconds(1);

    private readonly ManualClock clock = new();

    private static TimeSpan Ms(long milliseconds) => TimeSpan.FromMilliseconds(milliseconds);

    [Fact]
    public void ABucketStartsFullAndRefusesWhenEmpty()
    {
        var bucket = new TokenBucket(3, 1, Second, clock);
        Assert.Equal(3, bucket.Available());
        Assert.True(bucket.TryAcquire());
        Assert.True(bucket.TryAcquire());
        Assert.True(bucket.TryAcquire());
        Assert.False(bucket.TryAcquire());
        Assert.Equal(0, bucket.Available());
    }

    [Fact]
    public void ItRefillsContinuouslyAndNeverAboveCapacity()
    {
        var bucket = new TokenBucket(10, 5, Second, clock);
        Assert.True(bucket.TryAcquire(10));
        clock.Advance(Ms(500));
        Assert.Equal(2, bucket.Available()); // 5 per second for half a second is 2.5 tokens
        clock.Advance(Ms(100));
        Assert.Equal(3, bucket.Available());
        clock.Advance(TimeSpan.FromHours(1));
        Assert.Equal(10, bucket.Available());
    }

    [Fact]
    public void ManySmallStepsAddUpExactly()
    {
        var bucket = new TokenBucket(10, 3, Second, clock);
        bucket.TryAcquire(10);
        for (var i = 0; i < 999; i++)
        {
            clock.Advance(Ms(1));
            bucket.Available();
        }

        Assert.Equal(2, bucket.Available());
        clock.Advance(Ms(1));
        Assert.Equal(3, bucket.Available());
    }

    [Fact]
    public void AVeryLongPauseFillsTheBucketWithoutOverflowing()
    {
        var bucket = new TokenBucket(1000, 1000, Second, clock);
        bucket.TryAcquire(1000);
        clock.Advance(TimeSpan.FromDays(365 * 30));
        Assert.Equal(1000, bucket.Available());
    }

    [Fact]
    public void RetryAfterSaysHowLongUntilTheNextToken()
    {
        var bucket = new TokenBucket(5, 5, Second, clock);
        Assert.Equal(TimeSpan.Zero, bucket.RetryAfter());
        bucket.TryAcquire(5);
        Assert.Equal(Ms(200), bucket.RetryAfter());
        clock.Advance(Ms(150));
        Assert.Equal(Ms(50), bucket.RetryAfter());
        clock.Advance(Ms(50));
        Assert.Equal(TimeSpan.Zero, bucket.RetryAfter());
    }

    [Fact]
    public void WaitingForRetryAfterIsAlwaysEnough()
    {
        var bucket = new TokenBucket(3, 3, Second, clock);
        bucket.TryAcquire(3);
        clock.Advance(bucket.RetryAfter());
        Assert.Equal(1, bucket.Available()); // the wait is rounded up, not down
    }

    [Fact]
    public void AcquiringSeveralTokensIsAllOrNothing()
    {
        var bucket = new TokenBucket(5, 1, Second, clock);
        Assert.True(bucket.TryAcquire(3));
        Assert.False(bucket.TryAcquire(3), "only 2 left");
        Assert.Equal(2, bucket.Available()); // a refused request takes nothing
    }

    [Fact]
    public void ImpossibleBucketsAreRejected()
    {
        Assert.Throws<ArgumentOutOfRangeException>(() => new TokenBucket(0, 1, Second, clock));
        Assert.Throws<ArgumentOutOfRangeException>(() => new TokenBucket(1, 0, Second, clock));
        Assert.Throws<ArgumentOutOfRangeException>(() => new TokenBucket(1, 1, TimeSpan.Zero, clock));
    }

    [Fact]
    public void TheLimiterKeepsOneBucketPerClient()
    {
        var limiter = new RateLimiter(2, 1, TimeSpan.FromSeconds(10), clock);
        Assert.Equal(new Decision(true, 1, TimeSpan.Zero), limiter.Check("ada"));
        Assert.Equal(new Decision(true, 0, TimeSpan.Zero), limiter.Check("ada"));
        Assert.Equal(new Decision(false, 0, TimeSpan.FromSeconds(10)), limiter.Check("ada"));
        Assert.True(limiter.Check("linus").Allowed, "linus has another bucket");
        clock.Advance(TimeSpan.FromSeconds(4));
        Assert.Equal(new Decision(false, 0, TimeSpan.FromSeconds(6)), limiter.Check("ada"));
        clock.Advance(TimeSpan.FromSeconds(6));
        Assert.True(limiter.Check("ada").Allowed);
    }

    [Fact]
    public void ConcurrentRequestsNeverGetMoreThanTheCapacity()
    {
        var limiter = new RateLimiter(100, 1, TimeSpan.FromHours(1), clock);
        var decisions = new Decision[10_000];
        Parallel.For(0, decisions.Length, i => decisions[i] = limiter.Check("hot-key"));
        var remaining = decisions.Where(decision => decision.Allowed).Select(decision => (int)decision.Remaining);
        Assert.Equal(Enumerable.Range(0, 100), remaining.Order()); // each allowed request leaves one less
    }
}
