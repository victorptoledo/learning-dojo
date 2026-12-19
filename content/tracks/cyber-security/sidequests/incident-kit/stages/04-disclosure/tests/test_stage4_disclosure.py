"""Stage 4 contract: how outsiders report problems, and how you answer them."""

from datetime import UTC, date, datetime

from incident import Intake, business_days_after, parse_security_txt, publication_date

NOW = datetime(2026, 12, 18, tzinfo=UTC)

GOOD = """# Our security contacts
Contact: mailto:security@example.com
Contact: https://example.com/report
Expires: 2027-06-30T00:00:00Z
Preferred-Languages: en, pt
Policy: https://example.com/disclosure
Unknown-Field: kept out
"""


def test_a_good_security_txt():
    fields, problems = parse_security_txt(GOOD, NOW)
    assert problems == []
    assert fields["contact"] == ["mailto:security@example.com", "https://example.com/report"]
    assert fields["preferred-languages"] == ["en, pt"]
    assert "unknown-field" not in fields


def test_what_rfc_9116_requires():
    text = """contact: security@example.com
Expires: 2027-01-01T00:00:00Z
EXPIRES: 2027-02-01T00:00:00Z
Policy: http://example.com/policy
this line is broken
"""
    _, problems = parse_security_txt(text, NOW)
    assert problems == [
        "line 5: not a field",
        "expires appears 2 times",
        "contact must be a mailto:, https:// or tel: URI: security@example.com",
        "policy must use https: http://example.com/policy",
    ]
    assert parse_security_txt("Policy: https://x.example\n", NOW)[1] == ["no contact", "expires is required"]


def test_expiry_must_be_near_and_ahead():
    def problems(expires):
        return parse_security_txt(f"Contact: tel:+5511999999999\nExpires: {expires}\n", NOW)[1]

    assert problems("2026-12-01T00:00:00Z") == ["expires is in the past"]
    assert problems("2028-06-01T00:00:00Z") == ["expires is more than a year away"]
    assert problems("2027-03-01") == ["expires needs a time zone"]
    assert problems("next year") == ["expires is not a date: next year"]


def test_coordinated_disclosure_dates():
    assert publication_date(date(2026, 1, 10)) == date(2026, 4, 10)
    assert publication_date(date(2026, 1, 10), fix_released=date(2026, 1, 20)) == date(2026, 2, 19)
    assert publication_date(date(2026, 1, 10), fix_released=date(2026, 3, 30)) == date(2026, 4, 10)


def test_business_days():
    assert business_days_after(date(2026, 12, 18), 3) == date(2026, 12, 23)
    assert business_days_after(date(2026, 12, 21), 1) == date(2026, 12, 22)


def report(reporter, location="https://shop.example.com/search?q=1", kind="XSS", asset="shop"):
    return {"reporter": reporter, "asset": asset, "kind": kind, "location": location}


def test_one_case_per_problem_and_credit_to_the_first():
    intake = Intake()
    assert intake.receive(report("ana"), date(2026, 12, 18)) == ("new", "VR-001")
    assert intake.receive(report("bia", location="HTTPS://shop.example.com/search/#top", kind="xss"),
                          date(2026, 12, 19)) == ("duplicate", "VR-001")
    assert intake.receive(report("ana"), date(2026, 12, 20)) == ("duplicate", "VR-001")
    assert intake.receive(report("caio", kind="SQL injection"), date(2026, 12, 21)) == ("new", "VR-002")
    assert intake.cases["VR-001"]["reporters"] == ["ana", "bia"]
    assert intake.credit("VR-001") == "ana"


def test_acknowledgements_within_three_business_days():
    intake = Intake()
    intake.receive(report("ana"), date(2026, 12, 18))
    intake.receive(report("bia", kind="CSRF"), date(2026, 12, 18))
    intake.receive(report("caio", kind="IDOR"), date(2026, 12, 21))
    intake.acknowledge("VR-002", date(2026, 12, 28))
    intake.acknowledge("VR-003", date(2026, 12, 22))
    assert intake.late_acknowledgements(date(2026, 12, 23)) == ["VR-002"]
    assert intake.late_acknowledgements(date(2026, 12, 24)) == ["VR-001", "VR-002"]
