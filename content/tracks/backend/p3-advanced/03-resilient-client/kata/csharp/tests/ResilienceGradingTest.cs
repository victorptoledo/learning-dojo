using Xunit;

namespace Dojo.Tests;

public sealed class ResilienceGradingTest
{
    private static readonly RetryPolicy Retry =
        new(5, TimeSpan.FromMilliseconds(100), 2, TimeSpan.FromMilliseconds(500));

    private static readonly TimeSpan OpenFor = TimeSpan.FromSeconds(30);
    private static readonly TimeSpan Patience = TimeSpan.FromSeconds(5);

    private readonly FakeClock clock = new();
    private readonly List<TimeSpan> sleeps = [];
    private int calls;

    private CircuitBreaker Breaker(int failureThreshold) => new(failureThreshold, OpenFor, clock);

    private ResilientClient Client(CircuitBreaker breaker) => new(Retry, breaker, delay =>
    {
        sleeps.Add(delay);
        return Task.CompletedTask;
    });

    /// <summary>An action that fails this many times, and counts its calls.</summary>
    private Func<Task<string>> Service(int failures, Exception? error = null) => async () =>
    {
        await Task.Yield();
        return ++calls <= failures ? throw error ?? new TransientException("down") : "ok";
    };

    private static async Task Fail(CircuitBreaker breaker, int times = 1)
    {
        for (var i = 0; i < times; i++)
        {
            await Assert.ThrowsAsync<TransientException>(
                () => breaker.CallAsync(() => Task.FromException<string>(new TransientException("down"))));
        }
    }

    private static Task<string> Succeed() => Task.FromResult("ok");

    [Theory]
    [InlineData(1, 0)]
    [InlineData(2, 100)]
    [InlineData(3, 200)]
    [InlineData(4, 400)]
    [InlineData(5, 500)]
    [InlineData(9, 500)]
    public void DelaysGrowExponentiallyAndAreCapped(int attempt, int expected) =>
        Assert.Equal(TimeSpan.FromMilliseconds(expected), Retry.DelayBefore(attempt));

    [Fact]
    public async Task TransientFailuresAreRetriedWithTheBackoffDelays()
    {
        Assert.Equal("ok", await Client(Breaker(10)).ExecuteAsync(Service(2)));
        Assert.Equal(3, calls);
        Assert.Equal([TimeSpan.FromMilliseconds(100), TimeSpan.FromMilliseconds(200)], sleeps);
    }

    [Fact]
    public async Task PermanentFailuresAreNotRetried()
    {
        var bug = new ArgumentException("400: bad request");
        var thrown = await Assert.ThrowsAsync<ArgumentException>(() => Client(Breaker(10)).ExecuteAsync(Service(9, bug)));
        Assert.Same(bug, thrown);
        Assert.Equal(1, calls);
        Assert.Empty(sleeps);
    }

    [Fact]
    public async Task AfterTheLastAttemptTheLastFailureIsThrown()
    {
        await Assert.ThrowsAsync<TransientException>(() => Client(Breaker(10)).ExecuteAsync(Service(99)));
        Assert.Equal((5, 4), (calls, sleeps.Count));
    }

    [Fact]
    public async Task TheBreakerOpensAfterConsecutiveFailuresAndFailsFast()
    {
        var breaker = Breaker(3);
        for (var i = 0; i < 3; i++)
        {
            Assert.Equal(CircuitState.Closed, breaker.State);
            await Assert.ThrowsAsync<TransientException>(() => breaker.CallAsync(Service(99)));
        }

        Assert.Equal(CircuitState.Open, breaker.State);
        await Assert.ThrowsAsync<CircuitOpenException>(() => breaker.CallAsync(Service(99)));
        Assert.Equal(3, calls); // an open circuit does not call the dependency
    }

    [Fact]
    public async Task AnyExceptionCountsAsAFailure()
    {
        var breaker = Breaker(1);
        await Assert.ThrowsAsync<FormatException>(() => breaker.CallAsync(Service(1, new FormatException("bug"))));
        Assert.Equal(CircuitState.Open, breaker.State);
    }

    [Fact]
    public async Task ASuccessResetsTheFailureCount()
    {
        var breaker = Breaker(3);
        await Fail(breaker, 2);
        Assert.Equal("ok", await breaker.CallAsync(Succeed));
        await Fail(breaker, 2);
        Assert.Equal(CircuitState.Closed, breaker.State); // only consecutive failures count
    }

    [Fact]
    public async Task AfterTheOpenDurationOneTrialCallDecides()
    {
        var breaker = Breaker(2);
        await Fail(breaker, 2);
        clock.Advance(TimeSpan.FromSeconds(29));
        Assert.Equal(CircuitState.Open, breaker.State);
        clock.Advance(TimeSpan.FromSeconds(1));
        Assert.Equal(CircuitState.HalfOpen, breaker.State);
        await Fail(breaker);
        Assert.Equal(CircuitState.Open, breaker.State); // a failed trial opens it again
        clock.Advance(OpenFor);
        Assert.Equal("ok", await breaker.CallAsync(Succeed));
        Assert.Equal(CircuitState.Closed, breaker.State);
        await Fail(breaker);
        Assert.Equal(CircuitState.Closed, breaker.State); // the count starts again
    }

    [Fact]
    public async Task RetriesStopAsSoonAsTheCircuitOpens()
    {
        await Assert.ThrowsAsync<CircuitOpenException>(() => Client(Breaker(2)).ExecuteAsync(Service(99)));
        Assert.Equal((2, 2), (calls, sleeps.Count));
    }

    [Fact]
    public async Task CallsOverlap()
    {
        var breaker = Breaker(1);
        var answer = new TaskCompletionSource<string>();
        var first = Task.Run(() => breaker.CallAsync(() => answer.Task));
        var second = Task.Run(() => breaker.CallAsync(Succeed));
        Assert.Equal("ok", await second.WaitAsync(Patience));
        answer.SetResult("first");
        Assert.Equal("first", await first.WaitAsync(Patience));
    }

    [Fact]
    public async Task OnlyOneTrialRunsAtATime()
    {
        var breaker = Breaker(1);
        await Fail(breaker);
        clock.Advance(OpenFor);
        var started = new TaskCompletionSource();
        var answer = new TaskCompletionSource<string>();
        var trial = Task.Run(() => breaker.CallAsync(() =>
        {
            started.SetResult();
            return answer.Task;
        }));
        await started.Task.WaitAsync(Patience);
        await Assert.ThrowsAsync<CircuitOpenException>(
            () => Task.Run(() => breaker.CallAsync(Service(0))).WaitAsync(Patience));
        Assert.Equal(0, calls);
        answer.SetResult("ok");
        Assert.Equal("ok", await trial.WaitAsync(Patience));
        Assert.Equal(CircuitState.Closed, breaker.State);
        Assert.Equal("ok", await breaker.CallAsync(Service(0)));
    }
}
