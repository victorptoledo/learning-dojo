using Xunit;

namespace Dojo.Tests;

public class FencedLeaseGradingTests
{
    private static readonly TimeSpan Duration = TimeSpan.FromSeconds(10);
    private readonly FakeClock clock = new();
    private readonly LeaseManager leases;

    public FencedLeaseGradingTests() => leases = new LeaseManager(Duration, clock);

    private Lease Acquire(string owner)
    {
        var lease = leases.TryAcquire(owner);
        Assert.NotNull(lease);
        return lease;
    }

    [Fact]
    public void A_lease_blocks_everyone_until_it_expires()
    {
        var a = Acquire("a");
        Assert.Equal(new Lease("a", 1, clock.GetUtcNow() + Duration), a);
        Assert.Null(leases.TryAcquire("a")); // even the holder must renew, not acquire
        clock.Advance(TimeSpan.FromMilliseconds(9_999));
        Assert.Null(leases.TryAcquire("b"));
        Assert.Equal(a, leases.Current());
        clock.Advance(TimeSpan.FromMilliseconds(1));
        Assert.Null(leases.Current()); // expired at exactly ExpiresAt
        Assert.Equal(2, Acquire("b").Token);
    }

    [Fact]
    public void Renewing_extends_the_lease_and_keeps_the_token()
    {
        var a = Acquire("a");
        clock.Advance(TimeSpan.FromSeconds(6));
        Assert.Equal(new Lease("a", 1, clock.GetUtcNow() + Duration), leases.Renew(a));
        clock.Advance(TimeSpan.FromSeconds(6));
        Assert.Null(leases.TryAcquire("b")); // the renewal is still live
        Assert.NotNull(leases.Renew(a)); // renewing with the earlier copy of the same lease works
    }

    [Fact]
    public void An_expired_or_superseded_lease_cannot_be_renewed()
    {
        var a = Acquire("a");
        clock.Advance(Duration);
        Assert.Null(leases.Renew(a));
        var b = Acquire("b");
        Assert.Null(leases.Renew(a)); // a's token is no longer the live one
        Assert.NotNull(leases.Renew(b));
    }

    [Fact]
    public void Releasing_lets_the_next_owner_in_with_a_higher_token()
    {
        var a = Acquire("a");
        Assert.True(leases.Release(a));
        Assert.False(leases.Release(a), "already released");
        var b = Acquire("b");
        Assert.Equal(2, b.Token);
        Assert.False(leases.Release(a), "a stale lease cannot release the live one");
        Assert.Equal(b, leases.Current());
        Assert.Null(leases.Renew(a));
    }

    [Fact]
    public void Tokens_strictly_increase_across_every_handover()
    {
        for (var i = 0; i < 20; i++)
        {
            var lease = Acquire($"w{i}");
            Assert.Equal(i + 1, lease.Token);
            if (i % 2 == 0)
            {
                leases.Release(lease);
            }
            else
            {
                clock.Advance(TimeSpan.FromSeconds(11));
            }
        }
    }

    [Fact]
    public void The_store_rejects_a_holder_that_woke_up_after_losing_its_lease()
    {
        var store = new FencedStore();
        var a = Acquire("a");
        store.Write("report", "A started", a.Token);
        clock.Advance(TimeSpan.FromSeconds(15));
        var b = Acquire("b");
        store.Write("report", "B", b.Token);
        Assert.Throws<StaleTokenException>(() => store.Write("report", "A", a.Token));
        Assert.Equal("B", store.Read("report"));
        Assert.Equal(2, store.HighestToken);
    }

    [Fact]
    public void The_holder_may_write_many_times_and_newer_tokens_always_pass()
    {
        var store = new FencedStore();
        Assert.Equal(0, store.HighestToken);
        store.Write("k", "1", 5);
        store.Write("k", "2", 5);
        store.Write("other", "x", 7);
        Assert.Equal("2", store.Read("k"));
        Assert.Throws<StaleTokenException>(() => store.Write("k", "3", 6));
        Assert.Equal("2", store.Read("k")); // a rejected write changes nothing
        Assert.Null(store.Read("missing"));
    }

    [Fact]
    public void It_is_safe_to_act_only_before_the_margin()
    {
        var a = Acquire("a");
        var margin = TimeSpan.FromSeconds(2);
        Assert.True(leases.IsSafeToAct(a, margin));
        clock.Advance(TimeSpan.FromMilliseconds(7_999));
        Assert.True(leases.IsSafeToAct(a, margin));
        clock.Advance(TimeSpan.FromMilliseconds(1));
        Assert.False(leases.IsSafeToAct(a, margin), "inside the safety margin");
        var renewed = leases.Renew(a);
        Assert.NotNull(renewed);
        Assert.True(leases.IsSafeToAct(renewed, margin));
        leases.Release(renewed);
        Assert.False(leases.IsSafeToAct(renewed, margin), "released");
    }

    [Fact]
    public async Task Only_one_of_many_concurrent_callers_gets_the_lease()
    {
        for (var round = 0; round < 20; round++)
        {
            var manager = new LeaseManager(Duration, clock);
            using var start = new Barrier(16);
            var attempts = Enumerable.Range(0, 16).Select(i => Task.Factory.StartNew(
                () =>
                {
                    start.SignalAndWait();
                    return manager.TryAcquire($"w{i}");
                },
                CancellationToken.None,
                TaskCreationOptions.LongRunning,
                TaskScheduler.Default)).ToArray();
            var won = (await Task.WhenAll(attempts)).Where(lease => lease is not null);
            Assert.Equal(1, Assert.Single(won)!.Token);
        }
    }

    [Fact]
    public void A_lease_must_last_a_positive_time()
    {
        Assert.ThrowsAny<ArgumentException>(() => new LeaseManager(TimeSpan.Zero, clock));
        Assert.ThrowsAny<ArgumentException>(() => new LeaseManager(TimeSpan.FromSeconds(-1), clock));
    }
}
