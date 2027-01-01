using Xunit;

namespace Dojo.Tests;

public class EventWindowGradingTests
{
    private sealed record Event(long Timestamp, string User, int Latency);

    /// <summary>Compares every answer with a scan of the live events.</summary>
    private static void AssertMatches(EventWindow window, List<Event> live, long now)
    {
        Assert.Equal(now, window.Now);
        Assert.Equal(live.Count, window.Count);
        Assert.Equal(live.Select(e => e.User).Distinct().Count(), window.DistinctUsers);
        Assert.All(["u0", "u1", "u2", "u3", "nobody"], user =>
            Assert.Equal(live.Count(e => e.User == user), window.CountFor(user)));
        Assert.Equal(live.Max(e => (int?)e.Latency), window.MaxLatency);
        Assert.Equal(live.Average(e => (double?)e.Latency), window.AverageLatency);
    }

    [Fact]
    public void Random_streams_match_a_slow_window()
    {
        var random = new Random(21);
        for (var round = 0; round < 40; round++)
        {
            var size = random.Next(1, 51);
            var window = new EventWindow(size);
            var events = new List<Event>();
            var now = 0L;
            for (var step = 0; step < 300; step++)
            {
                now += random.Next(8);
                if (random.Next(5) == 0)
                {
                    window.AdvanceTo(now);
                }
                else
                {
                    var added = new Event(now, $"u{random.Next(4)}", random.Next(6));
                    events.Add(added);
                    window.Record(added.Timestamp, added.User, added.Latency);
                }
                AssertMatches(window, [.. events.Where(e => e.Timestamp > now - size)], now);
            }
        }
    }

    [Fact]
    public void The_boundary_is_exclusive()
    {
        var window = new EventWindow(10);
        window.Record(5, "a", 1);
        window.AdvanceTo(14);
        Assert.True(window.Count == 1, "5 > 14 - 10");
        window.AdvanceTo(15);
        AssertMatches(window, [], 15);
    }

    [Fact]
    public void Equal_latencies_leave_one_at_a_time()
    {
        var window = new EventWindow(3);
        window.Record(1, "a", 7);
        window.Record(2, "b", 7);
        window.Record(3, "c", 2);
        window.AdvanceTo(4);
        Assert.True(window.MaxLatency == 7, "the second 7 is still there");
        window.AdvanceTo(5);
        Assert.Equal(2, window.MaxLatency);
    }

    [Fact]
    public void Bad_input_is_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => new EventWindow(0));
        var window = new EventWindow(100);
        window.Record(50, "a", 1);
        Assert.ThrowsAny<ArgumentException>(() => window.Record(49, "a", 1));
        Assert.ThrowsAny<ArgumentException>(() => window.AdvanceTo(10));
        Assert.ThrowsAny<ArgumentException>(() => window.Record(60, " ", 1));
        Assert.ThrowsAny<ArgumentException>(() => window.Record(60, null!, 1));
        Assert.ThrowsAny<ArgumentException>(() => window.Record(60, "a", -1));
        Assert.True(window.Now == 50, "a refused event does not move the clock");
        window.Record(50, "b", 3);
        Assert.True(window.Count == 2, "the same timestamp is fine");
    }

    [Fact]
    public void A_million_events_with_a_large_window_are_fast() => Limit.Within(5, () =>
    {
        var window = new EventWindow(200_000);
        var checksum = 0.0;
        for (var t = 1; t <= 1_000_000; t++)
        {
            window.Record(t, $"user{t % 5_000}", t % 1_000 == 0 ? 5_000 : (int)(t * 7_919L % 1_000));
            checksum += window.Count + window.DistinctUsers + window.MaxLatency!.Value + window.AverageLatency!.Value;
        }
        Assert.True(checksum > 0);
        Assert.Equal(200_000, window.Count);
        Assert.Equal(5_000, window.DistinctUsers);
        Assert.Equal(5_000, window.MaxLatency);
    });
}
