import hashlib

from blob_store import BlobStore
from envelope import Envelope


class ClaimCheck:
    """Small payloads travel inline; large ones go to the blob store under their content hash."""

    def __init__(self, store: BlobStore, inline_limit: int) -> None:
        if inline_limit < 0:
            raise ValueError("inline_limit must not be negative")
        self._store = store
        self._inline_limit = inline_limit

    def wrap(self, payload: bytes) -> Envelope:
        """The payload itself, or a claim on the blob store."""
        if len(payload) <= self._inline_limit:
            return Envelope(inline=payload)
        claim = _content_id(payload)
        if self._store.get(claim) is None:
            self._store.put(claim, payload)
        return Envelope(claim=claim)

    def unwrap(self, envelope: Envelope) -> bytes:
        """The payload, checked against its claim."""
        if envelope.claim is None:
            return envelope.inline or b""
        payload = self._store.get(envelope.claim)
        if payload is None:
            raise RuntimeError(f"claim not found: {envelope.claim}")
        if _content_id(payload) != envelope.claim:
            raise RuntimeError(f"claim corrupted: {envelope.claim}")
        return payload


def _content_id(payload: bytes) -> str:
    return f"sha256:{hashlib.sha256(payload).hexdigest()}"
