class Table:
    def add(self, prefix: str, via: str) -> None:
        raise NotImplementedError("todo")

    def remove(self, prefix: str) -> None:
        raise NotImplementedError("todo")

    def lookup(self, address: str) -> str | None:
        raise NotImplementedError("todo")

    def why(self, address: str) -> list[str]:
        raise NotImplementedError("todo")

    def useless(self) -> list[str]:
        raise NotImplementedError("todo")
