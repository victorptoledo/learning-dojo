using Xunit;

namespace Dojo.Tests;

public class ReplicatedStoreGradingTests
{
    private static Node[] Nodes(params string[] names) => [.. names.Select(name => new Node(name))];

    private static (ReplicatedStore Store, Node[] Nodes) OnePartition(params string[] names)
    {
        var nodes = Nodes(names);
        return (new ReplicatedStore([nodes]), nodes);
    }

    private static string KeyIn(ReplicatedStore store, int partition) =>
        Enumerable.Range(0, 1000).Select(i => $"key-{i}").First(key => store.PartitionFor(key) == partition);

    [Fact]
    public void The_constructor_rejects_empty_and_repeated_nodes()
    {
        Assert.ThrowsAny<ArgumentException>(() => new ReplicatedStore([]));
        Assert.ThrowsAny<ArgumentException>(() => new ReplicatedStore([Nodes("a"), []]));
        Assert.ThrowsAny<ArgumentException>(() => new ReplicatedStore([Nodes("a", "b"), Nodes("c", "a")]));
    }

    [Fact]
    public void Keys_go_to_the_leader_of_their_partition()
    {
        Node[][] partitions = [Nodes("a1", "a2"), Nodes("b1", "b2"), Nodes("c1", "c2")];
        var store = new ReplicatedStore(partitions);
        var session = new Session();
        var expected = new int[3];
        for (var i = 0; i < 60; i++)
        {
            var key = $"user:{i}";
            var partition = store.PartitionFor(key);
            Assert.Equal((int)(Hashing.Hash64(key) % 3), partition);
            Assert.Equal(++expected[partition], store.Put(session, key, $"v{i}"));
        }
        Assert.Equal(expected, partitions.Select(nodes => nodes[0].Position));
        Assert.All(partitions, nodes => Assert.Equal(0, nodes[1].Position)); // followers wait for Replicate
        Assert.Equal("b1", store.LeaderOf(1));
        Assert.Equal(1, store.EpochOf(2));
        foreach (var partition in new[] { 3, -1 })
        {
            Assert.ThrowsAny<ArgumentException>(() => store.LeaderOf(partition));
            Assert.ThrowsAny<ArgumentException>(() => store.EpochOf(partition));
        }
    }

    [Fact]
    public void Replicate_ships_entries_in_order_up_to_the_limit()
    {
        var (store, nodes) = OnePartition("a", "b", "c");
        var c = nodes[2];
        var session = new Session();
        for (var i = 1; i <= 5; i++)
        {
            store.Put(session, $"k{i}", $"v{i}");
        }
        Assert.Equal(5, store.Lag("b"));
        Assert.Equal(0, store.Lag("a"));
        Assert.ThrowsAny<ArgumentException>(() => store.Replicate(0));
        Assert.ThrowsAny<ArgumentException>(() => store.Lag("zed"));
        Assert.Equal(4, store.Replicate(2));
        Assert.Equal((3, 3), (store.Lag("b"), store.Lag("c")));
        c.Crash();
        Assert.Equal(3, store.Replicate(10)); // a follower that is down is skipped
        Assert.Equal(0, store.Lag("b"));
        c.Restart();
        Assert.Equal(3, store.Replicate(10));
        Assert.Equal(0, store.Replicate(10));
        Assert.Equal("v5", c.Get("k5"));
    }

    [Fact]
    public void Read_your_writes_picks_the_first_follower_that_has_the_write()
    {
        var (store, nodes) = OnePartition("a", "b", "c");
        var (leader, b, c) = (nodes[0], nodes[1], nodes[2]);
        var ada = new Session();
        store.Put(ada, "k", "old");
        store.Replicate(10);
        store.Put(ada, "k", "new");
        b.Crash();
        store.Replicate(10); // only c has "new"
        b.Restart();
        Assert.Equal("new", store.Get(ada, "k"));
        Assert.Equal((0, 0, 1), (leader.Reads, b.Reads, c.Reads));
        Assert.Equal("old", store.Get(new Session(), "k")); // a fresh session takes the first follower, b
        Assert.Equal(1, b.Reads);
        store.Put(ada, "k", "newest");
        Assert.Equal("newest", store.Get(ada, "k")); // nobody has it yet: the leader answers
        Assert.Equal(1, leader.Reads);
    }

    [Fact]
    public void Monotonic_reads_never_go_back_in_time()
    {
        var (store, nodes) = OnePartition("a", "b", "c");
        var (b, c) = (nodes[1], nodes[2]);
        var (writer, reader) = (new Session(), new Session());
        store.Put(writer, "comment", "first");
        store.Replicate(10);
        store.Put(writer, "comment", "edited");
        b.Crash();
        store.Replicate(10); // b at 1, c at 2
        b.Restart();
        c.Crash();
        Assert.Equal("first", store.Get(reader, "comment")); // b is the only follower up
        c.Restart();
        Assert.Equal("first", store.Get(reader, "comment"));
        b.Crash();
        Assert.Equal("edited", store.Get(reader, "comment")); // c is ahead: the reader moves forward
        b.Restart();
        var before = b.Reads;
        Assert.Equal("edited", store.Get(reader, "comment"));
        Assert.True(before == b.Reads, "the reader must not be sent back to b");
        Assert.Equal(new Token(1, 2), reader.Token(0));
    }

    [Fact]
    public void Followers_keep_serving_reads_while_the_leader_is_down()
    {
        var (store, nodes) = OnePartition("a", "b");
        var (old, fresh) = (new Session(), new Session());
        store.Put(old, "k", "1");
        store.Replicate(10);
        store.Put(fresh, "k", "2");
        nodes[0].Crash();
        Assert.Equal("1", store.Get(old, "k")); // b has everything this session saw
        Assert.Equal("1", store.Get(new Session(), "k"));
        Assert.Throws<LeaderUnavailableException>(() => store.Get(fresh, "k")); // only the leader had write 2
        Assert.Throws<LeaderUnavailableException>(() => store.Put(old, "k", "3"));
        Assert.Equal(0, store.Replicate(10));
    }

    [Fact]
    public void Failover_needs_a_dead_leader_and_a_live_follower()
    {
        var (store, nodes) = OnePartition("a", "b", "c");
        Assert.Throws<InvalidOperationException>(() => store.Failover(0)); // the leader is up
        Assert.ThrowsAny<ArgumentException>(() => store.Failover(1));
        Array.ForEach(nodes, node => node.Crash());
        Assert.Throws<LeaderUnavailableException>(() => store.Failover(0));
        Assert.Equal(("a", 1), (store.LeaderOf(0), store.EpochOf(0)));
    }

    [Fact]
    public void Failover_takes_the_most_advanced_follower_ties_by_list_order()
    {
        var (store, nodes) = OnePartition("a", "b", "c", "d");
        var session = new Session();
        store.Put(session, "k", "1");
        store.Put(session, "k", "2");
        store.Replicate(10);
        nodes[0].Crash();
        Assert.Equal(new Failover(0, "a", "b", 2, 0), store.Failover(0)); // b, c and d tie at 2
        Assert.Equal("2", store.Get(session, "k"));
        Assert.Equal(3, store.Put(session, "k", "3")); // the new leader continues the log
        Assert.Equal(new Token(2, 3), session.Token(0));
        Assert.Equal(2, nodes[1].EntriesAfter(2, 1)[0].Epoch);
        Assert.Equal(2, store.Replicate(10)); // c and d follow b; a is down
    }

    [Fact]
    public void A_session_whose_writes_survived_keeps_its_guarantees()
    {
        var (store, nodes) = OnePartition("a", "b", "c");
        var (kept, lost) = (new Session(), new Session());
        store.Put(kept, "k", "kept");
        store.Replicate(10);
        store.Put(lost, "k", "lost");
        nodes[0].Crash();
        Assert.Equal(1, store.Failover(0).LostWrites);
        Assert.Equal("kept", store.Get(kept, "k"));
        Assert.Equal(2, store.Put(kept, "k", "after"));
        Assert.Equal("after", store.Get(kept, "k"));
        for (var i = 0; i < 2; i++) // every call fails: the client must start a new session
        {
            Assert.Throws<LostWriteException>(() => store.Get(lost, "k"));
            Assert.Throws<LostWriteException>(() => store.Put(lost, "k", "again"));
        }
    }

    [Fact]
    public void Partitions_fail_over_independently()
    {
        var a = Nodes("a1", "a2");
        var store = new ReplicatedStore([a, Nodes("b1", "b2")]);
        var session = new Session();
        var (inA, inB) = (KeyIn(store, 0), KeyIn(store, 1));
        store.Put(session, inA, "a");
        store.Put(session, inB, "b"); // neither is replicated
        a[0].Crash();
        store.Failover(0);
        Assert.Throws<LostWriteException>(() => store.Get(session, inA));
        Assert.Equal("b", store.Get(session, inB));
        Assert.Equal((2, 1), (store.EpochOf(0), store.EpochOf(1)));
    }

    [Fact]
    public void An_old_leader_comes_back_without_its_lost_writes()
    {
        var (store, nodes) = OnePartition("a", "b");
        var a = nodes[0];
        var session = new Session();
        store.Put(session, "k", "1");
        store.Replicate(10);
        store.Put(session, "k", "lost-2");
        store.Put(session, "k", "lost-3");
        store.Put(session, "other", "lost-4");
        a.Crash();
        Assert.Equal(3, store.Failover(0).LostWrites);
        a.Restart();

        var fresh = new Session();
        Assert.Equal("1", store.Get(fresh, "k"));
        Assert.True(a.Reads == 0, "a still holds lost writes: it must not answer");
        store.Put(fresh, "k", "2");
        Assert.Equal(1, store.Replicate(10)); // a is cut back to position 1 and then gets the new write
        Assert.Equal(3, store.TruncatedEntries);
        Assert.Equal(2, a.Position);
        Assert.Equal("2", a.Get("k"));
        Assert.Null(a.Get("other"));
        Assert.Equal(0, store.Lag("a"));
    }

    [Fact]
    public void Only_writes_that_every_later_leader_had_survive_a_chain_of_failovers()
    {
        var (store, nodes) = OnePartition("a", "b", "c", "d");
        var (a, b, c, d) = (nodes[0], nodes[1], nodes[2], nodes[3]);
        var sessions = Enumerable.Range(0, 6).Select(_ => new Session()).ToList();
        for (var i = 0; i < 5; i++)
        {
            store.Put(sessions[i], "k", $"v{i + 1}");
        }
        store.Replicate(3); // b, c, d at 3
        c.Crash();
        d.Crash();
        store.Replicate(10); // b at 5
        a.Crash();
        Assert.Equal(new Failover(0, "a", "b", 2, 0), store.Failover(0));
        Assert.Equal(6, store.Put(sessions[5], "k", "v6"));
        b.Crash();
        c.Restart();
        Assert.Equal(new Failover(0, "b", "c", 3, 3), store.Failover(0)); // c only had 3 of b's 6 entries

        Assert.Equal("v3", store.Get(sessions[2], "k")); // write 3 is in every later leader's log
        Assert.Throws<LostWriteException>(() => store.Get(sessions[3], "k")); // survived epoch 2, not epoch 3
        Assert.Throws<LostWriteException>(() => store.Get(sessions[5], "k"));
        Node[] followers = [a, b, d];
        Array.ForEach(followers, node => node.Restart());
        Assert.Equal(4, store.Put(new Session(), "k", "v7"));
        store.Replicate(10);
        Assert.Equal(2 + 3, store.TruncatedEntries); // a drops 4 and 5, b drops 4, 5 and 6; d nothing
        Assert.All(followers, node => Assert.Equal((4, "v7"), (node.Position, node.Get("k"))));
    }

    [Fact]
    public void Two_stores_share_nothing()
    {
        var (first, nodes) = OnePartition("a", "b");
        var (second, _) = OnePartition("a", "b");
        first.Put(new Session(), "k", "1");
        nodes[0].Crash();
        first.Failover(0);
        nodes[0].Restart();
        first.Replicate(10);
        Assert.Equal(("b", 2, 1), (first.LeaderOf(0), first.EpochOf(0), first.TruncatedEntries));
        Assert.Equal(("a", 1, 0), (second.LeaderOf(0), second.EpochOf(0), second.TruncatedEntries));
    }
}
