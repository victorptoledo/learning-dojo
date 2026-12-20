"""Stage 2 contract: detection rules in the spirit of Sigma, with filters and thresholds."""

import pytest

from guard import matches, run_rules


def test_plain_fields_are_case_insensitive_and_lists_mean_any():
    event = {
        "event": "Process",
        "image": "C:\\Windows\\System32\\cmd.exe",
        "user": "Ana",
        "pid": 42,
    }
    assert matches({"event": "process"}, event)
    assert matches({"user": ["bob", "ana"]}, event)
    assert matches({"pid": 42}, event)
    assert not matches({"pid": "42"}, event)
    assert not matches({"parent": "x"}, event)
    assert matches({}, event)


def test_modifiers():
    event = {"cmd": "powershell -enc SQBFAFgA", "image": "/usr/bin/curl"}
    assert matches({"cmd|contains": "-ENC"}, event)
    assert matches({"cmd|startswith": "PowerShell"}, event)
    assert matches({"image|endswith": ["/wget", "/curl"]}, event)
    assert matches({"cmd|re": r"-enc\s+[A-Za-z0-9+/=]{8}"}, event)
    assert not matches({"cmd|re": r"^-enc"}, event)
    with pytest.raises(ValueError):
        matches({"cmd|sounds_like": "x"}, event)


ENCODED = {
    "id": "encoded-powershell",
    "level": "high",
    "selection": {"event": "process", "cmd|contains": ["-enc ", "-encodedcommand "]},
    "filter": {"user": "svc-backup"},
}
BRUTE = {
    "id": "ssh-brute-force",
    "level": "medium",
    "selection": {"event": "auth", "outcome": "failure"},
    "count": {"by": "src", "at_least": 3, "within": 60},
}


def test_a_simple_rule_alerts_once_per_event_and_respects_the_filter():
    events = [
        {"time": 10, "event": "process", "cmd": "powershell -enc AAA", "user": "ana"},
        {
            "time": 5,
            "event": "process",
            "cmd": "powershell -enc BBB",
            "user": "svc-backup",
        },
        {"time": 20, "event": "process", "cmd": "notepad", "user": "ana"},
    ]
    assert run_rules([ENCODED], events) == [
        {
            "rule": "encoded-powershell",
            "level": "high",
            "time": 10,
            "key": None,
            "events": 1,
        }
    ]


def failures(src, *times):
    return [
        {"time": t, "event": "auth", "outcome": "failure", "src": src} for t in times
    ]


def test_a_threshold_per_key_within_a_window():
    events = failures("10.0.0.5", 0, 30, 59) + failures("10.0.0.9", 0, 30)
    assert run_rules([BRUTE], events) == [
        {
            "rule": "ssh-brute-force",
            "level": "medium",
            "time": 59,
            "key": "10.0.0.5",
            "events": 3,
        }
    ]


def test_events_outside_the_window_do_not_count():
    assert run_rules([BRUTE], failures("1.2.3.4", 0, 30, 60)) == []
    assert run_rules([BRUTE], failures("1.2.3.4", 0, 30, 60, 61))[0]["time"] == 61


def test_after_an_alert_the_window_starts_again():
    alerts = run_rules([BRUTE], failures("1.2.3.4", 1, 2, 3, 4, 5, 6, 7))
    assert [a["time"] for a in alerts] == [3, 6]


def test_events_are_processed_in_time_order_and_alerts_sorted():
    events = failures("a", 50, 10, 30) + [
        {"time": 20, "event": "process", "cmd": "x -encodedcommand y", "user": "u"}
    ]
    alerts = run_rules([BRUTE, ENCODED], events)
    assert [(a["time"], a["rule"]) for a in alerts] == [
        (20, "encoded-powershell"),
        (50, "ssh-brute-force"),
    ]
