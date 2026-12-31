"""The properties HTTP gives each method."""

from http_messages import Method


def is_safe(method: Method) -> bool:
    """Whether the method asks for no change of state."""
    raise NotImplementedError("todo ")


def is_idempotent(method: Method) -> bool:
    """Whether sending the request twice has the same intended effect as sending it once."""
    raise NotImplementedError("todo ")


def may_retry(method: Method, has_idempotency_key: bool) -> bool:
    """Whether a client may resend the request after a timeout without asking anyone."""
    raise NotImplementedError("todo ")
