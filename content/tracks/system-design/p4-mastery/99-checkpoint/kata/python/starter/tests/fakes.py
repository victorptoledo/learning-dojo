from cells import CellDownError, CellMap, ControlPlaneDownError, Request


class FakeCell:
    """A cell that can be down, fail its health check, or crash on a poison request."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.down = False
        self.fails_ping = False
        self.pings = 0
        self.handled: list[Request] = []

    def handle(self, request: Request) -> str:
        self.handled.append(request)
        self.down = self.down or "poison" in request.body
        if self.down:
            raise CellDownError(self.name)
        return f"{self.name}:{request.body}"

    def ping(self) -> bool:
        self.pings += 1
        if self.down:
            raise CellDownError(self.name)
        return not self.fails_ping


class FakeControlPlane:
    """Publishes whatever the test sets, and counts the calls. Without a map, it is down."""

    def __init__(self) -> None:
        self.next: CellMap | None = None
        self.calls = 0

    def latest(self) -> CellMap:
        self.calls += 1
        if self.next is None:
            raise ControlPlaneDownError
        return self.next
