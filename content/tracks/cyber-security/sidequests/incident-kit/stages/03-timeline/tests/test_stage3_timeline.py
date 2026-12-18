"""Stage 3 contract: one timeline from sources with time zones and wrong clocks, and evidence custody."""

import hashlib

import pytest

from incident import custody, response_metrics, timeline, to_utc, verify_custody

SOURCES = {
    "firewall": {"utc_offset": 0, "skew": 0},
    "web": {"utc_offset": 1, "skew": 0},
    "laptop": {"utc_offset": -5, "skew": 90},
}


def test_to_utc():
    assert (
        to_utc("2026-03-10T10:00:00", SOURCES["web"]).isoformat()
        == "2026-03-10T09:00:00+00:00"
    )
    assert (
        to_utc("2026-03-10T05:01:30", SOURCES["laptop"]).isoformat()
        == "2026-03-10T10:00:00+00:00"
    )
    assert (
        to_utc("2026-03-10T12:00:00+02:00", SOURCES["web"]).isoformat()
        == "2026-03-10T10:00:00+00:00"
    )


EVENTS = [
    {"source": "web", "time": "2026-03-10T11:02:00", "message": "POST /admin 200"},
    {
        "source": "firewall",
        "time": "2026-03-10T10:00:00",
        "message": "allow 203.0.113.7 -> web:443",
    },
    {
        "source": "laptop",
        "time": "2026-03-10T05:05:30",
        "message": "powershell started",
    },
    {"source": "web", "time": "2026-03-10T11:02:00", "message": "POST /admin 200"},
    {
        "source": "firewall",
        "time": "2026-03-10T10:04:00Z",
        "message": "deny 203.0.113.7",
    },
]


def test_the_timeline_is_in_utc_order_without_duplicates():
    assert timeline(EVENTS, SOURCES) == [
        ("2026-03-10T10:00:00Z", "firewall", "allow 203.0.113.7 -> web:443"),
        ("2026-03-10T10:02:00Z", "web", "POST /admin 200"),
        ("2026-03-10T10:04:00Z", "firewall", "deny 203.0.113.7"),
        ("2026-03-10T10:04:00Z", "laptop", "powershell started"),
    ]


def test_an_unknown_source_is_refused():
    with pytest.raises(ValueError):
        timeline(
            [{"source": "printer", "time": "2026-03-10T10:00:00", "message": "x"}],
            SOURCES,
        )


def test_response_metrics():
    phases = {
        "compromise": "2026-03-10T10:00:00Z",
        "detected": "2026-03-10T13:30:00Z",
        "contained": "2026-03-10T15:00:00Z",
        "recovered": "2026-03-11T09:00:00Z",
    }
    assert response_metrics(phases) == {
        "time_to_detect": 210,
        "time_to_contain": 90,
        "time_to_recover": 1080,
    }
    assert response_metrics({"detected": "2026-03-10T13:30:00Z"}) == {
        "time_to_detect": None,
        "time_to_contain": None,
        "time_to_recover": None,
    }


def test_chain_of_custody():
    data = b"memory dump bytes"
    record = custody(data, "ana", "2026-03-10T15:10:00Z")
    assert record == {
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": 17,
        "collected_by": "ana",
        "at": "2026-03-10T15:10:00Z",
    }
    assert verify_custody(record, data)
    assert not verify_custody(record, data + b"!")
    assert not verify_custody(dict(record, size=16), data)
