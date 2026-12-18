"""Stage 5 contract: an incident moves through the response phases with evidence, in order."""

from datetime import datetime, timedelta

import pytest

from incident import Incident, PlaybookError

T0 = datetime(2026, 3, 10, 10, 0)


def minutes(n):
    return T0 + timedelta(minutes=n)


def triaged(severity="high", owner="ana"):
    incident = Incident("INC-7", T0)
    incident.advance(
        "triaged", "ana", minutes(20), {"severity": severity, "owner": owner}
    )
    return incident


def test_the_full_path():
    incident = triaged()
    incident.advance("contained", "bob", minutes(80), {"actions": ["isolated ws-07"]})
    incident.advance("eradicated", "bob", minutes(200), {"root_cause": "phished token"})
    incident.advance("recovered", "carla", minutes(300), {"verified_by": "carla"})
    incident.advance("closed", "bob", minutes(1500), {"lessons": "enforce FIDO2"})
    assert incident.state == "closed"
    assert [h[0] for h in incident.history] == [
        "detected",
        "triaged",
        "contained",
        "eradicated",
        "recovered",
        "closed",
    ]
    assert incident.durations() == {
        "detected": 20,
        "triaged": 60,
        "contained": 120,
        "eradicated": 100,
        "recovered": 1200,
    }


def test_states_cannot_be_skipped_or_repeated():
    incident = Incident("INC-1", T0)
    with pytest.raises(PlaybookError, match="next state is triaged"):
        incident.advance("contained", "ana", minutes(5), {"actions": ["x"]})
    incident = triaged()
    with pytest.raises(PlaybookError):
        incident.advance(
            "triaged", "ana", minutes(30), {"severity": "low", "owner": "ana"}
        )


def test_each_step_needs_its_evidence():
    incident = Incident("INC-2", T0)
    with pytest.raises(PlaybookError, match="triaged needs owner"):
        incident.advance("triaged", "ana", minutes(5), {"severity": "low"})
    with pytest.raises(PlaybookError, match="unknown severity"):
        incident.advance(
            "triaged", "ana", minutes(5), {"severity": "urgent", "owner": "ana"}
        )
    incident = triaged()
    with pytest.raises(PlaybookError, match="contained needs actions"):
        incident.advance("contained", "bob", minutes(30), {"actions": []})
    assert incident.state == "triaged"


def test_time_moves_forward():
    incident = triaged()
    with pytest.raises(PlaybookError, match="backwards"):
        incident.advance("contained", "bob", minutes(10), {"actions": ["x"]})


def close_ready(severity, owner="ana"):
    incident = triaged(severity, owner)
    incident.advance("contained", "bob", minutes(30), {"actions": ["x"]})
    incident.advance("eradicated", "bob", minutes(40), {"root_cause": "y"})
    incident.advance("recovered", "bob", minutes(50), {"verified_by": "bob"})
    return incident


def test_serious_incidents_are_closed_by_someone_else():
    incident = close_ready("critical")
    with pytest.raises(PlaybookError, match="someone other"):
        incident.advance("closed", "ana", minutes(60), {"lessons": "z"})
    incident.advance("closed", "dan", minutes(60), {"lessons": "z"})
    low = close_ready("low")
    low.advance("closed", "ana", minutes(60), {"lessons": "z"})
    assert low.state == "closed"


def test_containment_deadline_by_severity():
    critical = triaged("critical")
    assert not critical.containment_breached(minutes(239))
    assert critical.containment_breached(minutes(241))
    critical.advance("contained", "bob", minutes(230), {"actions": ["x"]})
    assert not critical.containment_breached(minutes(10_000))
    late = triaged("high")
    late.advance("contained", "bob", T0 + timedelta(hours=25), {"actions": ["x"]})
    assert late.containment_breached(T0 + timedelta(hours=26))
    assert not Incident("INC-9", T0).containment_breached(minutes(99_999))
