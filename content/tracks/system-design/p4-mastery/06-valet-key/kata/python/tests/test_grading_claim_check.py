import hashlib

import pytest
from blob_store import InMemoryBlobStore
from claim_check import ClaimCheck
from envelope import Envelope


@pytest.fixture
def store() -> InMemoryBlobStore:
    return InMemoryBlobStore()


@pytest.fixture
def claims(store: InMemoryBlobStore) -> ClaimCheck:
    return ClaimCheck(store, 8)


def test_up_to_the_limit_the_payload_travels_inline_and_the_store_is_not_touched(claims, store):
    for payload in (b"12345678", b""):
        envelope = claims.wrap(payload)
        assert envelope == Envelope(inline=payload)
        assert claims.unwrap(envelope) == payload
    assert store.puts == 0


def test_the_claim_is_the_content_hash(claims):
    payload = b"123456789"
    envelope = claims.wrap(payload)
    assert envelope == Envelope(claim=f"sha256:{hashlib.sha256(payload).hexdigest()}")
    assert claims.unwrap(envelope) == payload


def test_the_same_payload_is_stored_once(claims, store):
    first = claims.wrap(b"a large payload")
    assert claims.wrap(b"a large payload") == first
    assert store.puts == 1
    claims.wrap(b"another large payload")
    assert store.puts == 2


def test_a_missing_or_corrupted_blob_is_an_error_naming_the_claim(claims, store):
    envelope = claims.wrap(b"a large payload")
    store.blobs[envelope.claim] = b"something else"
    with pytest.raises(RuntimeError, match=envelope.claim):
        claims.unwrap(envelope)
    with pytest.raises(RuntimeError, match="sha256:00"):
        claims.unwrap(Envelope(claim="sha256:00"))


def test_the_limit_must_not_be_negative(store):
    with pytest.raises(ValueError):
        ClaimCheck(store, -1)
