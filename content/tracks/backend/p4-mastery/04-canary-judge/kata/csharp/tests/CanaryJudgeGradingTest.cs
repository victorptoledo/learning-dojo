using Xunit;

namespace Dojo.Tests;

public sealed class CanaryJudgeGradingTest
{
    private static readonly Thresholds Limits = new(500, 0.01, 0.2);

    private static List<long> OneTo(int count) => [.. Enumerable.Range(1, count).Select(i => (long)i)];

    private static Window Side(long requests, long errors, Func<long, long>? latency = null) =>
        new(requests, errors, [.. OneTo(100).Select(latency ?? (i => i))]);

    private static void AssertJudged(Decision decision, string[] reasons, Window baseline, Window canary)
    {
        var verdict = CanaryJudge.Judge(baseline, canary, Limits);
        Assert.Equal(reasons, verdict.Reasons);
        Assert.Equal(decision, verdict.Decision);
    }

    [Theory]
    [InlineData(100, 99)]
    [InlineData(200, 198)]
    [InlineData(101, 100)]
    [InlineData(1, 1)]
    [InlineData(0, 0)]
    public void P99IsTheNearestRank(int count, long expected) => Assert.Equal(expected, CanaryJudge.P99(OneTo(count)));

    [Fact]
    public void P99DoesNotReorderTheListOfTheCaller()
    {
        List<long> latencies = [30, 10, 20];
        Assert.Equal(30, CanaryJudge.P99(latencies));
        Assert.Equal([30, 10, 20], latencies);
    }

    [Fact]
    public void TooLittleTrafficOnEitherSideMeansHold()
    {
        AssertJudged(Decision.Hold, ["not enough traffic"], Side(1_000, 0), Side(499, 400));
        AssertJudged(Decision.Hold, ["not enough traffic"], Side(499, 400), Side(1_000, 0));
        AssertJudged(Decision.Promote, [], Side(500, 0), Side(500, 0));
    }

    [Fact]
    public void TheErrorRateIsComparedWithTheBaselineAndNotWithZero()
    {
        AssertJudged(Decision.Promote, [], Side(1_000, 50), Side(1_000, 60));
        AssertJudged(Decision.Rollback, ["error rate 6.10% vs 5.00%"], Side(1_000, 50), Side(1_000, 61));
    }

    [Fact]
    public void TheP99MayGrowOnlyByTheAllowedFraction()
    {
        var baseline = Side(1_000, 0, i => i * 3); // p99 297
        AssertJudged(Decision.Promote, [], baseline, Side(1_000, 0, i => i >= 99 ? 356 : i * 3));
        AssertJudged(
            Decision.Rollback, ["p99 latency 357 ms vs 297 ms"], baseline, Side(1_000, 0, i => i >= 99 ? 357 : i * 3));
    }

    [Fact]
    public void EveryReasonIsReported() =>
        AssertJudged(
            Decision.Rollback,
            ["error rate 10.00% vs 0.00%", "p99 latency 990 ms vs 99 ms"],
            Side(1_000, 0),
            Side(1_000, 100, i => i * 10));

    [Fact]
    public void ImpossibleCountsAreRejected()
    {
        Assert.ThrowsAny<ArgumentException>(() => CanaryJudge.Judge(Side(1_000, 0), Side(10, 11), Limits));
        Assert.ThrowsAny<ArgumentException>(() => CanaryJudge.Judge(Side(10, -1), Side(1_000, 0), Limits));
    }
}
