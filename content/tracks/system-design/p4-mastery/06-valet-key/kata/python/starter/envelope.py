from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Envelope:
    """A message on the bus: either the payload itself (inline) or a claim on the blob store."""

    inline: bytes | None = None
    claim: str | None = None
