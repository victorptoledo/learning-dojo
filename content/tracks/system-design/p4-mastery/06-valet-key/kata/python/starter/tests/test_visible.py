from datetime import timedelta

from blob_store import InMemoryBlobStore
from check import Check
from claim_check import ClaimCheck
from fake_clock import FakeClock
from permission import Permission
from valet_keys import ValetKeys


def test_a_tampered_size_limit_is_caught():
    keys = ValetKeys(b"0123456789abcdef0123456789abcdef", FakeClock())
    url = keys.issue("uploads/cat.jpg", Permission.WRITE, timedelta(minutes=10), 1_000_000)
    assert keys.verify(url, Permission.WRITE, 500_000) == Check.OK
    tampered = url.replace("max=1000000", "max=9000000000")
    assert keys.verify(tampered, Permission.WRITE, 5_000_000) == Check.BAD_SIGNATURE


def test_a_large_payload_travels_as_a_claim():
    claims = ClaimCheck(InMemoryBlobStore(), 16)
    big = b"a payload that is longer than sixteen bytes"
    envelope = claims.wrap(big)
    assert envelope.inline is None
    assert claims.unwrap(envelope) == big
