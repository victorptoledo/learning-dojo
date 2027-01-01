from typing import Protocol


class BlobStore(Protocol):
    """Object storage, as the claim check sees it."""

    def put(self, blob_id: str, data: bytes) -> None: ...

    def get(self, blob_id: str) -> bytes | None: ...


class InMemoryBlobStore:
    """A blob store in memory that counts its writes."""

    def __init__(self) -> None:
        self.puts = 0
        self.blobs: dict[str, bytes] = {}

    def put(self, blob_id: str, data: bytes) -> None:
        self.puts += 1
        self.blobs[blob_id] = data

    def get(self, blob_id: str) -> bytes | None:
        return self.blobs.get(blob_id)
