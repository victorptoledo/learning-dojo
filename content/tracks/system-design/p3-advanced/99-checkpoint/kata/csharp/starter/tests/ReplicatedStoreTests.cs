using Xunit;

namespace Dojo.Tests;

public class ReplicatedStoreTests
{
    private readonly Node leader = new("a1");
    private readonly Node f1 = new("a2");
    private readonly Node f2 = new("a3");
    private readonly ReplicatedStore store;

    public ReplicatedStoreTests() => store = new ReplicatedStore([[leader, f1, f2]]);

    [Fact]
    public void You_read_your_own_write_even_before_it_is_replicated()
    {
        var ada = new Session();
        Assert.Equal(1, store.Put(ada, "profile:ada", "v1"));
        Assert.Equal("v1", store.Get(ada, "profile:ada")); // the followers are behind: ask the leader
        Assert.Null(store.Get(new Session(), "profile:ada")); // a new session may read a stale follower
        Assert.Equal(1, store.Lag("a2"));

        Assert.Equal(2, store.Replicate(10));
        Assert.Equal(0, store.Lag("a2"));
        var leaderReads = leader.Reads;
        Assert.Equal("v1", store.Get(ada, "profile:ada"));
        Assert.Equal(leaderReads, leader.Reads); // a caught-up follower answers now
    }

    [Fact]
    public void Failover_promotes_the_most_advanced_follower_and_reports_what_was_lost()
    {
        var session = new Session();
        store.Put(session, "k", "1");
        store.Put(session, "k", "2");
        store.Replicate(1); // a2 and a3 at 1
        f1.Crash();
        store.Replicate(1); // a3 at 2
        store.Put(session, "k", "3"); // only the leader has 3
        f1.Restart();
        leader.Crash();

        Assert.Equal(new Failover(0, "a1", "a3", 2, 1), store.Failover(0));
        Assert.Equal("a3", store.LeaderOf(0));
        Assert.Throws<LostWriteException>(() => store.Get(session, "k")); // it saw write 3, which is gone
        store.Replicate(10); // a2 catches up from the new leader
        Assert.Equal("2", store.Get(new Session(), "k"));
    }
}
