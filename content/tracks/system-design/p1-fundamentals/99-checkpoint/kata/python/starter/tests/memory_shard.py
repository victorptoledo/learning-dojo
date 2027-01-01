from shard import ShardUnavailableError


class MemoryShard:
    """An in-memory shard the tests can break and repair, counting the calls it gets."""

    def __init__(self) -> None:
        self.data: dict[str, str] = {}
        self.failing = False
        self.answers_ping = True
        self.puts = self.gets = self.pings = 0

    def put(self, key: str, value: str) -> None:
        self.puts += 1
        if self.failing:
            raise ShardUnavailableError("down")
        self.data[key] = value

    def get(self, key: str) -> str | None:
        self.gets += 1
        if self.failing:
            raise ShardUnavailableError("down")
        return self.data.get(key)

    def ping(self) -> bool:
        self.pings += 1
        return self.answers_ping and not self.failing
