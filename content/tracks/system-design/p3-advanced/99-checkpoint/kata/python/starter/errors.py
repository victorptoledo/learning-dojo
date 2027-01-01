class NodeDownError(Exception):
    """Raised by every call to a node that is down."""


class LeaderUnavailableError(Exception):
    """The partition needs its leader (or a new one) and has none that can answer."""


class LostWriteError(Exception):
    """The session saw a write that a failover lost: start a new session."""
