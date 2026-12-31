from blob_store import BlobStore
from envelope import Envelope


class ClaimCheck:
    """Small payloads travel inline; large ones go to the blob store under their content hash."""

    def __init__(self, store: BlobStore, inline_limit: int) -> None:
        raise NotImplementedError("todo claim check")

    def wrap(self, payload: bytes) -> Envelope:
        """The payload itself, or a claim on the blob store."""
        raise NotImplementedError("todo wrap")

    def unwrap(self, envelope: Envelope) -> bytes:
        """The payload, checked against its claim."""
        raise NotImplementedError("todo unwrap")
