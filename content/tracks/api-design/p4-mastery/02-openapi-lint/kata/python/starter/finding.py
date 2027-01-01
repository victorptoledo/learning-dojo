from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    """One violation of the style guide."""

    rule: str
    """The rule id, for example "operation-id"."""

    pointer: str
    """Where it is, as an RFC 6901 JSON Pointer, for example "/paths/~1orders/get"."""

    message: str
    """What is wrong, for a human."""
