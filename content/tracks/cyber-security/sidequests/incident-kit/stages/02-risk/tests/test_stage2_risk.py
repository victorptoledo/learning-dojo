"""Stage 2 contract: risk ratings and a vulnerability backlog held to SLAs."""

from datetime import date

import pytest

from incident import SLA_DAYS, due_date, mean_time_to_remediate, overdue, residual, risk


def test_risk_matrix():
    assert risk(1, 1) == (1, "low")
    assert risk(2, 2) == (4, "low")
    assert risk(1, 5) == (5, "medium")
    assert risk(3, 3) == (9, "medium")
    assert risk(2, 5) == (10, "high")
    assert risk(4, 4) == (16, "high")
    assert risk(4, 5) == (20, "critical")
    assert risk(5, 5) == (25, "critical")
    with pytest.raises(ValueError):
        risk(0, 3)
    with pytest.raises(ValueError):
        risk(3, 6)


def test_residual_risk():
    assert residual(20, 0.6) == 8
    assert residual(25, 0) == 25
    assert residual(9, 1) == 0
    with pytest.raises(ValueError):
        residual(9, 1.5)


def test_due_dates_follow_the_sla():
    assert SLA_DAYS == {"critical": 7, "high": 30, "medium": 90, "low": 180}
    assert due_date(date(2026, 1, 1), "critical") == date(2026, 1, 8)
    assert due_date(date(2026, 1, 31), "high") == date(2026, 3, 2)


FINDINGS = [
    {"id": "VULN-1", "severity": "critical", "found": date(2026, 3, 1), "fixed": None},
    {"id": "VULN-2", "severity": "high", "found": date(2026, 2, 1), "fixed": None},
    {
        "id": "VULN-3",
        "severity": "high",
        "found": date(2026, 2, 1),
        "fixed": date(2026, 2, 20),
    },
    {"id": "VULN-4", "severity": "medium", "found": date(2026, 3, 10), "fixed": None},
    {"id": "VULN-5", "severity": "critical", "found": date(2026, 3, 9), "fixed": None},
    {
        "id": "VULN-6",
        "severity": "critical",
        "found": date(2026, 2, 1),
        "fixed": date(2026, 2, 4),
    },
    {
        "id": "VULN-7",
        "severity": "high",
        "found": date(2026, 1, 1),
        "fixed": date(2026, 2, 15),
    },
]


def test_overdue_findings_most_late_first():
    assert overdue(FINDINGS, date(2026, 3, 16)) == [("VULN-2", 13), ("VULN-1", 8)]
    assert overdue(FINDINGS, date(2026, 3, 17)) == [
        ("VULN-2", 14),
        ("VULN-1", 9),
        ("VULN-5", 1),
    ]
    assert overdue(FINDINGS, date(2026, 3, 1)) == []


def test_mean_time_to_remediate_per_severity():
    assert mean_time_to_remediate(FINDINGS) == {"high": 32.0, "critical": 3.0}
    assert mean_time_to_remediate([]) == {}
