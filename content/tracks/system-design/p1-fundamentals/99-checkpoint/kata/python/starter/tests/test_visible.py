from memory_shard import MemoryShard
from sharded_client import ShardedClient


def test_a_value_written_can_be_read_back():
    client = ShardedClient({name: MemoryShard() for name in "abc"}, 50, 2, 3)
    assert client.put("user:42", "Ada") == 2
    assert client.get("user:42") == "Ada"
