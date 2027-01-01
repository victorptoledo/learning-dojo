import pytest
from hash_ring import HashRing
from memory_shard import MemoryShard
from shard import UnavailableError
from sharded_client import ShardedClient


def cluster(
    names: str, replicas: int, threshold: int
) -> tuple[ShardedClient, dict[str, MemoryShard]]:
    shards = {name: MemoryShard() for name in names}
    return ShardedClient(shards, 100, replicas, threshold), shards


def preference(key: str, replicas: int, names: str) -> list[str]:
    ring = HashRing(100)
    for name in names:
        ring.add(name)
    return ring.nodes_for(key, replicas)


def test_writes_go_to_the_replicas_of_the_preference_list():
    client, shards = cluster("abcd", 2, 3)
    for i in range(50):
        assert client.put(f"k{i}", f"v{i}") == 2
        holders = {name for name, shard in shards.items() if f"k{i}" in shard.data}
        assert holders == set(preference(f"k{i}", 2, "abcd"))


def test_a_failing_replica_is_marked_down_after_consecutive_failures():
    client, shards = cluster("abc", 2, 2)
    owner = preference("user:1", 2, "abc")[0]
    broken = shards[owner]
    broken.failing = True
    assert client.put("user:1", "x") == 1, "the other replica still acknowledges"
    assert owner in client.healthy(), "one failure is not enough"
    assert client.put("user:1", "y") == 1
    assert owner not in client.healthy(), "two consecutive failures mark it down"
    calls = broken.puts
    client.put("user:1", "z")
    assert broken.puts == calls, "a shard that is down is not called"
    assert client.get("user:1") == "z"


def test_a_success_resets_the_failure_count():
    client, shards = cluster("abc", 1, 2)
    shard = shards[preference("order:9", 1, "abc")[0]]
    shard.failing = True
    with pytest.raises(UnavailableError):
        client.put("order:9", "1")
    shard.failing = False
    assert client.put("order:9", "2") == 1
    shard.failing = True
    with pytest.raises(UnavailableError):
        client.put("order:9", "3")
    assert client.healthy() == ["a", "b", "c"], "fail, succeed, fail is not two in a row"


def test_reads_fall_back_to_the_next_replica():
    client, shards = cluster("abc", 2, 1)
    client.put("cart:5", "3 items")
    owner = preference("cart:5", 2, "abc")[0]
    shards[owner].failing = True
    assert client.get("cart:5") == "3 items"
    assert owner not in client.healthy()


def test_the_bloom_filters_skip_shards_that_never_saw_the_key():
    client, shards = cluster("abc", 2, 3)
    assert client.get("never-written") is None
    assert client.skipped_by_filter() == 2
    assert [shard.gets for shard in shards.values()] == [0, 0, 0], "nobody is asked for it"
    client.put("known", "v")
    assert client.get("known") == "v"
    assert client.skipped_by_filter() == 2


def test_when_every_replica_is_down_writes_fail_and_reads_are_empty():
    client, shards = cluster("abc", 2, 1)
    client.put("session:3", "token")
    for owner in preference("session:3", 2, "abc"):
        shards[owner].failing = True
    with pytest.raises(UnavailableError):
        client.put("session:3", "new")
    assert client.get("session:3") is None


def test_probe_brings_back_only_shards_that_answer():
    client, shards = cluster("abc", 3, 1)
    for shard in shards.values():
        shard.failing = True
    with pytest.raises(UnavailableError):
        client.put("k", "v")
    assert client.healthy() == []
    shards["a"].failing = shards["b"].failing = False
    shards["b"].answers_ping = False
    client.probe()
    assert client.healthy() == ["a"]
    assert client.put("k", "v") == 1
    pings = shards["a"].pings
    client.probe()
    assert shards["a"].pings == pings, "healthy shards are not pinged"


def test_invalid_clients_are_refused():
    one = {"a": MemoryShard()}
    for arguments in [({}, 10, 1, 1), (one, 0, 1, 1), (one, 10, 0, 1), (one, 10, 1, 0)]:
        with pytest.raises(ValueError):
            ShardedClient(*arguments)
