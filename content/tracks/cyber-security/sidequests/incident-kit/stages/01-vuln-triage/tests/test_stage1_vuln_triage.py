"""Stage 1 contract: vulnerabilities ranked by exploitation and exposure, held to deadlines."""

from datetime import date

import pytest

from incident import days_to_fix, due, plan, priority


def vuln(id, cvss=5.0, epss=0.01, kev=False, reachable=True, internet_facing=False, asset_tier=2,
         found=date(2026, 12, 1), fixed=None):
    return {"id": id, "cvss": cvss, "epss": epss, "kev": kev, "reachable": reachable,
            "internet_facing": internet_facing, "asset_tier": asset_tier, "found": found, "fixed": fixed}


def test_exploitation_and_exposure_beat_the_score():
    assert priority(vuln("a", cvss=7.5, kev=True, internet_facing=True)) == "P1"
    assert priority(vuln("b", cvss=9.8, reachable=False, kev=True, internet_facing=True)) == "P4"
    assert priority(vuln("c", cvss=6.0, kev=True)) == "P2"
    assert priority(vuln("d", cvss=4.0, epss=0.6)) == "P2"
    assert priority(vuln("e", cvss=9.1, internet_facing=True)) == "P2"
    assert priority(vuln("f", cvss=9.1)) == "P3"
    assert priority(vuln("g", cvss=3.0, epss=0.12)) == "P3"
    assert priority(vuln("h", cvss=3.0)) == "P4"


def test_crown_jewels_move_up_one_level_but_never_to_p1():
    assert priority(vuln("i", cvss=3.0, asset_tier=1)) == "P3"
    assert priority(vuln("j", cvss=7.0, asset_tier=1)) == "P2"
    assert priority(vuln("k", cvss=9.5, internet_facing=True, asset_tier=1)) == "P2"
    assert priority(vuln("l", cvss=9.5, reachable=False, asset_tier=1)) == "P4"


def test_bad_scores_are_refused():
    with pytest.raises(ValueError, match="x: cvss 11 is not between 0 and 10"):
        priority(vuln("x", cvss=11))
    with pytest.raises(ValueError, match="y: epss 1.5 is not between 0 and 1"):
        priority(vuln("y", epss=1.5))


def test_deadlines_follow_the_priority():
    assert due(vuln("a", kev=True, internet_facing=True)) == date(2026, 12, 4)
    assert due(vuln("h", cvss=3.0)) == date(2027, 3, 1)


def test_the_plan():
    findings = [
        vuln("h", cvss=3.0),
        vuln("a", kev=True, internet_facing=True),
        vuln("f", cvss=9.1),
        vuln("d", epss=0.6, found=date(2026, 12, 10)),
        vuln("e", cvss=9.2, internet_facing=True, fixed=date(2026, 12, 9)),
        vuln("c", kev=True),
    ]
    exceptions = {
        "f": {"until": date(2027, 1, 31), "approved_by": "ciso", "reason": "vendor patch in January"},
        "c": {"until": date(2026, 12, 15), "approved_by": "ciso", "reason": "expired"},
        "h": {"until": date(2027, 6, 1), "approved_by": "", "reason": "no approver"},
    }
    assert plan(findings, date(2026, 12, 20), exceptions) == [
        {"id": "a", "priority": "P1", "due": date(2026, 12, 4), "status": "overdue 16 days"},
        {"id": "c", "priority": "P2", "due": date(2026, 12, 15), "status": "overdue 5 days"},
        {"id": "e", "priority": "P2", "due": date(2026, 12, 15), "status": "fixed"},
        {"id": "d", "priority": "P2", "due": date(2026, 12, 24), "status": "due in 4 days"},
        {"id": "f", "priority": "P3", "due": date(2026, 12, 31), "status": "excepted until 2027-01-31"},
        {"id": "h", "priority": "P4", "due": date(2027, 3, 1), "status": "due in 71 days"},
    ]


def test_days_to_fix_is_a_median_per_priority():
    findings = [
        vuln("a1", kev=True, internet_facing=True, fixed=date(2026, 12, 3)),
        vuln("a2", kev=True, internet_facing=True, fixed=date(2026, 12, 6)),
        vuln("c1", kev=True, fixed=date(2026, 12, 11)),
        vuln("c2", kev=True, fixed=date(2026, 12, 21)),
        vuln("c3", kev=True, fixed=date(2026, 12, 31)),
        vuln("h1", cvss=3.0),
    ]
    assert days_to_fix(findings) == {"P1": 3.5, "P2": 20}
