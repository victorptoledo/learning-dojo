"""Stage 5 contract: numbers that show risk going down, for people who do not read CVEs."""

from datetime import date

import pytest

from incident import coverage, csf_gaps, kev_exposure, trend

ASSETS = [
    {"id": "shop", "owner": "ana", "mfa": True, "secret_scanning": True, "internet_facing": True},
    {"id": "api", "owner": "bia", "mfa": True, "secret_scanning": False, "internet_facing": True},
    {"id": "erp", "owner": None, "mfa": False, "secret_scanning": True, "internet_facing": False},
]


def test_control_coverage():
    assert coverage(ASSETS) == {"owner": 66.7, "mfa": 66.7, "secret_scanning": 66.7}
    assert coverage(ASSETS[:1]) == {"owner": 100.0, "mfa": 100.0, "secret_scanning": 100.0}
    assert coverage([]) == {"owner": 0.0, "mfa": 0.0, "secret_scanning": 0.0}


def test_open_kev_on_the_internet():
    findings = [
        {"id": "v1", "kev": True, "asset": "shop", "found": date(2026, 12, 1)},
        {"id": "v2", "kev": True, "asset": "erp", "found": date(2026, 11, 1)},
        {"id": "v3", "kev": True, "asset": "api", "found": date(2026, 11, 20), "fixed": date(2026, 11, 25)},
        {"id": "v4", "kev": False, "asset": "api", "found": date(2026, 10, 1)},
        {"id": "v5", "kev": True, "asset": "api", "found": date(2026, 12, 1)},
        {"id": "v6", "kev": True, "asset": "api", "found": date(2026, 11, 2)},
    ]
    assert kev_exposure(findings, ASSETS, date(2026, 12, 18)) == [("v6", 46), ("v1", 17), ("v5", 17)]


def test_csf_coverage_and_gaps():
    controls = [
        {"id": "asset-inventory", "csf": ["ID"]},
        {"id": "mfa", "csf": ["PR"]},
        {"id": "edr", "csf": ["PR", "DE"]},
        {"id": "policy", "csf": ["GV"]},
    ]
    assert csf_gaps(controls) == {
        "covered": {"Govern": 1, "Identify": 1, "Protect": 2, "Detect": 1},
        "gaps": ["Respond", "Recover"],
    }
    with pytest.raises(ValueError, match="x: unknown CSF function XX"):
        csf_gaps([{"id": "x", "csf": ["XX"]}])


def test_trend_in_plain_words():
    previous = {"p1_fix_days": 9, "kev_open": 4, "mfa_coverage": 61.0, "phishing_reports": 30, "owners": 80.0}
    current = {"p1_fix_days": 5, "kev_open": 6, "mfa_coverage": 75.5, "phishing_reports": 30, "owners": 79.0}
    assert trend(previous, current) == [
        "kev_open: 4 -> 6 (worse)",
        "mfa_coverage: 61.0 -> 75.5 (better)",
        "owners: 80.0 -> 79.0 (worse)",
        "p1_fix_days: 9 -> 5 (better)",
    ]
