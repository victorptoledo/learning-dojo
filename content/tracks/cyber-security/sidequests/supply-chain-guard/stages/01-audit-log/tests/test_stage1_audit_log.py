"""Stage 1 contract: an audit log where any change, deletion or truncation shows."""

import copy
import hashlib
import hmac

from guard import GENESIS, AuditLog, canonical, link, mac, verify

KEY = b"checkpoint-key"


def log_of(n=4):
    log = AuditLog(KEY)
    for i in range(n):
        log.append({"actor": f"user{i}", "action": "login", "ok": i % 2 == 0})
    return log


def test_canonical_json_is_stable():
    assert canonical({"b": 1, "a": "é"}) == '{"a":"é","b":1}'.encode()
    assert canonical({"a": [1, 2]}) == canonical({"a": [1, 2]})


def test_entries_are_chained():
    log = log_of(3)
    first, second, _ = log.entries
    assert first["index"] == 0 and first["prev"] == GENESIS
    assert (
        first["hash"]
        == hashlib.sha256(GENESIS.encode() + canonical(first["record"])).hexdigest()
    )
    assert second["prev"] == first["hash"]
    assert second["hash"] == link(first["hash"], second["record"])


def test_an_untouched_log_verifies():
    log = log_of()
    assert verify(log.entries) == (True, None, None)
    assert verify(log.entries, log.checkpoint(), KEY) == (True, None, None)
    assert verify([]) == (True, None, None)


def test_a_changed_record_is_found():
    entries = copy.deepcopy(log_of().entries)
    entries[2]["record"]["ok"] = False
    assert verify(entries) == (False, 2, "hash")


def test_a_recomputed_hash_breaks_the_next_link():
    entries = copy.deepcopy(log_of().entries)
    entries[1]["record"]["actor"] = "mallory"
    entries[1]["hash"] = link(entries[1]["prev"], entries[1]["record"])
    assert verify(entries) == (False, 2, "prev")


def test_a_deleted_entry_is_found():
    entries = copy.deepcopy(log_of().entries)
    del entries[1]
    assert verify(entries) == (False, 1, "index")


def test_truncation_needs_a_checkpoint():
    log = log_of(5)
    checkpoint = log.checkpoint()
    assert verify(log.entries[:3]) == (True, None, None)
    assert verify(log.entries[:3], checkpoint, KEY) == (False, 3, "truncated")


def test_the_checkpoint_is_authenticated():
    log = log_of()
    checkpoint = log.checkpoint()
    assert checkpoint == {
        "index": 3,
        "hash": log.entries[3]["hash"],
        "mac": hmac.new(
            KEY, f"3:{log.entries[3]['hash']}".encode(), hashlib.sha256
        ).hexdigest(),
    }
    assert mac(KEY, 3, log.entries[3]["hash"]) == checkpoint["mac"]
    assert verify(log.entries, checkpoint, b"wrong key") == (False, 3, "checkpoint")
    forged = dict(checkpoint, hash="f" * 64)
    assert verify(log.entries, forged, KEY) == (False, 3, "checkpoint")


def test_a_rewritten_log_does_not_match_the_checkpoint():
    log = log_of()
    checkpoint = log.checkpoint()
    rewritten = AuditLog(KEY)
    for entry in log.entries:
        rewritten.append(dict(entry["record"], ok=True))
    assert verify(rewritten.entries) == (True, None, None)
    assert verify(rewritten.entries, checkpoint, KEY) == (False, 3, "checkpoint")


def test_an_empty_log_has_no_checkpoint():
    try:
        AuditLog(KEY).checkpoint()
    except ValueError:
        return
    raise AssertionError("expected ValueError")
