"""What can go wrong with a call. Written for you."""


class TransientError(Exception):
    """A failure worth retrying: a timeout, a dropped connection, a 503."""


class CircuitOpenError(Exception):
    """The circuit is open: the call was not even attempted."""

    def __init__(self) -> None:
        super().__init__("circuit open")
