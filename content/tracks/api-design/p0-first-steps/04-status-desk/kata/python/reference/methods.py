"""The properties HTTP gives each method."""

from http_messages import Method


def is_safe(method: Method) -> bool:
    """Whether the method asks for no change of state."""
    return method in (Method.GET, Method.HEAD, Method.OPTIONS)


def is_idempotent(method: Method) -> bool:
    """Whether sending the request twice has the same intended effect as sending it once."""
    return method not in (Method.POST, Method.PATCH)


def may_retry(method: Method, has_idempotency_key: bool) -> bool:
    """Whether a client may resend the request after a timeout without asking anyone."""
    return is_idempotent(method) or has_idempotency_key
