using Xunit;

namespace Dojo.Tests;

public class ShardedClientGradingTests
{
    private readonly Dictionary<string, MemoryShard> shards = [];

    private ShardedClient Client(string names, int replicas, int threshold)
    {
        foreach (var name in names)
        {
            shards[name.ToString()] = new MemoryShard();
        }
        return new ShardedClient(shards.ToDictionary(entry => entry.Key, entry => (IShard)entry.Value), 100, replicas, threshold);
    }

    private IReadOnlyList<string> Preference(string key, int replicas)
    {
        var ring = new HashRing(100);
        foreach (var name in shards.Keys)
        {
            ring.Add(name);
        }
        return ring.NodesFor(key, replicas);
    }

    [Fact]
    public void Writes_go_to_the_replicas_of_the_preference_list()
    {
        var client = Client("abcd", 2, 3);
        for (var i = 0; i < 50; i++)
        {
            Assert.Equal(2, client.Put($"k{i}", $"v{i}"));
            var holders = shards.Where(entry => entry.Value.Data.ContainsKey($"k{i}")).Select(entry => entry.Key);
            Assert.Equal(Preference($"k{i}", 2).Order(), holders.Order());
        }
    }

    [Fact]
    public void A_failing_replica_is_marked_down_after_consecutive_failures()
    {
        var client = Client("abc", 2, 2);
        var owner = Preference("user:1", 2)[0];
        var broken = shards[owner];
        broken.Failing = true;
        Assert.Equal(1, client.Put("user:1", "x"));
        Assert.Contains(owner, client.Healthy);
        Assert.Equal(1, client.Put("user:1", "y"));
        Assert.DoesNotContain(owner, client.Healthy);
        var calls = broken.Puts;
        client.Put("user:1", "z");
        Assert.True(calls == broken.Puts, "a shard that is down is not called");
        Assert.Equal("z", client.Get("user:1"));
    }

    [Fact]
    public void A_success_resets_the_failure_count()
    {
        var client = Client("abc", 1, 2);
        var shard = shards[Preference("order:9", 1)[0]];
        shard.Failing = true;
        Assert.Throws<UnavailableException>(() => client.Put("order:9", "1"));
        shard.Failing = false;
        Assert.Equal(1, client.Put("order:9", "2"));
        shard.Failing = true;
        Assert.Throws<UnavailableException>(() => client.Put("order:9", "3"));
        Assert.Equal(["a", "b", "c"], client.Healthy);
    }

    [Fact]
    public void Reads_fall_back_to_the_next_replica()
    {
        var client = Client("abc", 2, 1);
        client.Put("cart:5", "3 items");
        var owner = Preference("cart:5", 2)[0];
        shards[owner].Failing = true;
        Assert.Equal("3 items", client.Get("cart:5"));
        Assert.DoesNotContain(owner, client.Healthy);
    }

    [Fact]
    public void The_bloom_filters_skip_shards_that_never_saw_the_key()
    {
        var client = Client("abc", 2, 3);
        Assert.Null(client.Get("never-written"));
        Assert.Equal(2, client.SkippedByFilter);
        Assert.All(shards.Values, shard => Assert.Equal(0, shard.Gets));
        client.Put("known", "v");
        Assert.Equal("v", client.Get("known"));
        Assert.Equal(2, client.SkippedByFilter);
    }

    [Fact]
    public void When_every_replica_is_down_writes_fail_and_reads_are_empty()
    {
        var client = Client("abc", 2, 1);
        client.Put("session:3", "token");
        foreach (var owner in Preference("session:3", 2))
        {
            shards[owner].Failing = true;
        }
        Assert.Throws<UnavailableException>(() => client.Put("session:3", "new"));
        Assert.Null(client.Get("session:3"));
    }

    [Fact]
    public void Probe_brings_back_only_shards_that_answer()
    {
        var client = Client("abc", 3, 1);
        foreach (var shard in shards.Values)
        {
            shard.Failing = true;
        }
        Assert.Throws<UnavailableException>(() => client.Put("k", "v"));
        Assert.Empty(client.Healthy);
        shards["a"].Failing = false;
        shards["b"].Failing = false;
        shards["b"].AnswersPing = false;
        client.Probe();
        Assert.Equal(["a"], client.Healthy);
        Assert.Equal(1, client.Put("k", "v"));
        var pings = shards["a"].Pings;
        client.Probe();
        Assert.True(pings == shards["a"].Pings, "healthy shards are not pinged");
    }

    [Fact]
    public void Invalid_clients_are_refused()
    {
        var one = new Dictionary<string, IShard> { ["a"] = new MemoryShard() };
        Assert.ThrowsAny<ArgumentException>(() => new ShardedClient(new Dictionary<string, IShard>(), 10, 1, 1));
        Assert.ThrowsAny<ArgumentException>(() => new ShardedClient(one, 0, 1, 1));
        Assert.ThrowsAny<ArgumentException>(() => new ShardedClient(one, 10, 0, 1));
        Assert.ThrowsAny<ArgumentException>(() => new ShardedClient(one, 10, 1, 0));
    }
}
