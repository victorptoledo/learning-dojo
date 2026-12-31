using Xunit;

namespace Dojo.Tests;

public class QuorumStoreGradingTests
{
    private readonly Replica r0 = new("r0");
    private readonly Replica r1 = new("r1");
    private readonly Replica r2 = new("r2");

    private QuorumStore Store(int w, int r) => new([r0, r1, r2], w, r);

    [Fact]
    public void Overlap_is_w_plus_r_greater_than_n()
    {
        Assert.True(Store(2, 2).Overlapping);
        Assert.True(Store(3, 1).Overlapping);
        Assert.False(Store(1, 1).Overlapping);
        Assert.False(Store(1, 2).Overlapping);
    }

    [Fact]
    public void Versions_grow_and_writes_reach_every_replica_that_is_up()
    {
        var store = Store(2, 2);
        Assert.Equal(1, store.Put("k", "a"));
        Assert.Equal(2, store.Put("k", "b"));
        Assert.All([r0, r1, r2], replica => Assert.Equal(new Versioned("b", 2), replica.Stored("k")));
    }

    [Fact]
    public void A_write_succeeds_with_w_acknowledgements_and_fails_below()
    {
        var store = Store(2, 2);
        r0.Up = false;
        Assert.Equal(1, store.Put("k", "a"));
        r1.Up = false;
        Assert.Throws<QuorumNotReachedException>(() => store.Put("k", "b"));
        Assert.Equal(new Versioned("b", 2), r2.Stored("k"));
        Assert.Null(r0.Stored("k"));
        r0.Up = r1.Up = true;
        Assert.Equal(3, store.Put("k", "c"));
    }

    [Fact]
    public void Overlapping_quorums_hide_a_failed_replica_and_repair_it()
    {
        var store = Store(2, 2);
        r0.Up = false;
        store.Put("cart", "2 books");
        r0.Up = true;
        r1.Up = false;
        Assert.Equal("2 books", store.Get("cart"));
        Assert.Equal(new Versioned("2 books", 1), r0.Stored("cart"));
        Assert.Equal(1, store.ReadRepairs);
    }

    [Fact]
    public void Without_overlap_a_read_can_be_stale()
    {
        var store = Store(1, 1);
        store.Put("price", "10");
        r1.Up = r2.Up = false;
        store.Put("price", "12");
        r0.Up = false;
        r1.Up = r2.Up = true;
        Assert.Equal("10", store.Get("price"));
    }

    [Fact]
    public void A_read_asks_only_r_replicas_in_order()
    {
        var store = Store(3, 2);
        store.Put("k", "v");
        store.Get("k");
        Assert.Equal((1, 1, 0), (r0.Reads, r1.Reads, r2.Reads));
        r0.Up = false;
        store.Get("k");
        Assert.Equal((2, 1), (r1.Reads, r2.Reads));
    }

    [Fact]
    public void Read_repair_fixes_only_stale_or_missing_answers()
    {
        var store = Store(1, 3);
        store.Put("k", "old");
        r1.Up = r2.Up = false;
        store.Put("k", "new");
        r1.Up = r2.Up = true;
        var writes = r0.Writes;
        Assert.Equal("new", store.Get("k"));
        Assert.Equal(2, store.ReadRepairs);
        Assert.True(writes == r0.Writes, "r0 was already up to date");
        Assert.Equal(new Versioned("new", 2), r2.Stored("k"));
        store.Get("k");
        Assert.True(store.ReadRepairs == 2, "nothing left to repair");
    }

    [Fact]
    public void A_missing_key_reads_as_null_and_needs_no_repair()
    {
        var store = Store(2, 2);
        Assert.Null(store.Get("nothing"));
        Assert.Equal(0, store.ReadRepairs);
    }

    [Fact]
    public void A_read_fails_without_r_answers()
    {
        var store = Store(1, 2);
        store.Put("k", "v");
        r0.Up = r1.Up = false;
        Assert.Throws<QuorumNotReachedException>(() => store.Get("k"));
    }

    [Fact]
    public void Impossible_quorums_are_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => new QuorumStore([], 1, 1));
        Assert.ThrowsAny<ArgumentException>(() => Store(0, 1));
        Assert.ThrowsAny<ArgumentException>(() => Store(4, 1));
        Assert.ThrowsAny<ArgumentException>(() => Store(1, 0));
        Assert.ThrowsAny<ArgumentException>(() => Store(1, 4));
    }
}
