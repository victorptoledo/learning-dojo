from collections.abc import AsyncIterator


class StreamFilter:
    def __init__(self, secrets: list[str], replacement: str = "[hidden]") -> None:
        if not secrets or not all(secrets):
            raise ValueError("a secret cannot be empty")
        self._secrets = sorted({_simple(secret) for secret in secrets}, key=len, reverse=True)
        self._replacement = replacement
        self._waiting = ""
        self._closed = False
        self.found = 0

    def feed(self, piece: str) -> str:
        if self._closed:
            raise RuntimeError("the stream is over")
        self._waiting += piece
        return self._release(final=False)

    def close(self) -> str:
        self._closed = True
        return self._release(final=True)

    def _release(self, *, final: bool) -> str:
        shown: list[str] = []
        text, simple = self._waiting, _simple(self._waiting)
        at = 0
        while at < len(text):
            rest = simple[at:]
            if not final and any(len(secret) > len(rest) and secret.startswith(rest) for secret in self._secrets):
                break
            secret = next((secret for secret in self._secrets if rest.startswith(secret)), None)
            if secret:
                self.found += 1
                shown.append(self._replacement)
                at += len(secret)
            else:
                shown.append(text[at])
                at += 1
        self._waiting = text[at:]
        return "".join(shown)


def _simple(text: str) -> str:
    """Small letters, but always one character for one character."""
    return "".join(char.lower() if len(char.lower()) == 1 else char for char in text)


async def filtered(pieces: AsyncIterator[str], secrets: list[str]) -> AsyncIterator[str]:
    stream = StreamFilter(secrets)
    async for piece in pieces:
        if shown := stream.feed(piece):
            yield shown
    if shown := stream.close():
        yield shown
