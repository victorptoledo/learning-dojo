"""Characterisation tests: they pin today's behaviour of QuoteService, so they pass before and
after the refactoring. Keep them green while you move the code."""

import pytest
from outbox import AuditLog, SalesTeamMail
from quote_service import QuoteService


def make_service() -> tuple[QuoteService, AuditLog, SalesTeamMail]:
    audit, mail = AuditLog(), SalesTeamMail()
    return QuoteService(audit, mail), audit, mail


def test_a_plain_quote_only_pays_tax():
    service, audit, mail = make_service()
    quote = service.quote("ana", "chair", 2, 5000, False, None, False)
    assert quote.cents == 12_300
    assert quote.adjustments == ("tax 23%",)
    assert audit.entries() == ["ana chair x2 = 12300"]
    assert mail.outbox() == []


def test_every_rule_applies_in_order():
    service, _, mail = make_service()
    quote = service.quote("bo", "desk", 10, 10_000, True, "SAVE5", True)
    # 100000 -5% = 95000, -10% = 85500, -500 = 85000, +1500 = 86500, +23% = 106395
    assert quote.cents == 106_395
    assert quote.adjustments == ("bulk -5%", "vip -10%", "coupon SAVE5", "express +15.00", "tax 23%")
    assert mail.outbox() == ["Big quote for bo: 106395"]


def test_bad_requests_are_refused():
    service, _, _ = make_service()
    with pytest.raises(ValueError):
        service.quote(" ", "desk", 1, 100, False, None, False)
    with pytest.raises(ValueError):
        service.quote("ana", "desk", 0, 100, False, None, False)
