from collections.abc import AsyncIterator


class StreamFilter:
    def __init__(self, secrets: list[str], replacement: str = "[hidden]") -> None:
        raise NotImplementedError("todo")

    def feed(self, piece: str) -> str:
        raise NotImplementedError("todo")

    def close(self) -> str:
        raise NotImplementedError("todo")


async def filtered(pieces: AsyncIterator[str], secrets: list[str]) -> AsyncIterator[str]:
    raise NotImplementedError("todo")
    yield ""
