import ast
import dataclasses
from pathlib import Path

import pricing_steps
import pytest
from outbox import AuditLog, SalesTeamMail
from quote import Quote
from quote_engine import QuoteEngine
from quote_request import QuoteRequest
from quote_service import QuoteService


def desk(**changes: object) -> QuoteRequest:
    fields = {"customer": "cy", "product": "desk", "unit_cents": 10_000} | changes
    return QuoteRequest(**fields)  # type: ignore[arg-type]


def test_the_request_is_named_has_defaults_and_validates():
    request = QuoteRequest(customer="ana", product="pen")
    assert (request.quantity, request.unit_cents, request.vip, request.coupon, request.express) == (1, 0, False, None, False)
    assert dataclasses.is_dataclass(QuoteRequest) and QuoteRequest.__dataclass_params__.frozen
    assert all(field.kw_only for field in dataclasses.fields(QuoteRequest)), (
        "every field of QuoteRequest should be keyword-only, so no value lands in the wrong slot"
    )
    with pytest.raises(TypeError):
        QuoteRequest("ana", "pen")  # type: ignore[misc]
    with pytest.raises(ValueError, match="^customer is required$"):
        QuoteRequest(customer=" ", product="pen")
    with pytest.raises(ValueError):
        desk(quantity=0)
    with pytest.raises(ValueError):
        desk(unit_cents=-1)
    with pytest.raises(ValueError):
        QuoteRequest(customer="a", product="")


def test_the_standard_steps_price_like_before():
    engine = QuoteEngine(pricing_steps.standard())
    quote = engine.quote(desk(quantity=12, vip=True, coupon="SAVE5"))
    # 120000 -5% = 114000, -10% = 102600, -500 = 102100, +23% = 125583
    assert quote.cents == 125_583
    assert quote.adjustments == ("bulk -5%", "vip -10%", "coupon SAVE5", "tax 23%")
    assert engine.quote(QuoteRequest(customer="ana", product="free sample")) == Quote("ana", 0, ("tax 23%",))
    tiny = engine.quote(QuoteRequest(customer="b", product="x", unit_cents=300, coupon="SAVE5"))
    assert tiny.cents == 0, "a coupon never makes the price negative"


def test_each_step_works_alone():
    request = desk(quantity=10, express=True)
    start = Quote("cy", 100_000)
    assert pricing_steps.bulk_discount(request, start).cents == 95_000
    assert pricing_steps.vip_discount(request, start) == start, "a step that does not apply returns the quote unchanged"
    assert pricing_steps.express_shipping(request, start).cents == 101_500
    assert pricing_steps.tax(request, start).cents == 123_000


def test_new_steps_plug_in_anywhere_in_the_chain():
    def half_price(request: QuoteRequest, quote: Quote) -> Quote:
        return quote.adjusted(quote.cents // 2, "black friday -50%")

    steps = list(pricing_steps.standard())
    steps.insert(len(steps) - 1, half_price)
    quote = QuoteEngine(steps).quote(desk(quantity=2))
    assert quote.cents == 12_300
    assert quote.adjustments == ("black friday -50%", "tax 23%")
    assert QuoteEngine([]).quote(desk(quantity=2)).cents == 20_000


def test_listeners_hear_every_quote_until_they_unsubscribe():
    engine = QuoteEngine(pricing_steps.standard())
    heard = []
    with engine.subscribe(lambda request, quote: heard.append(f"{request.product}={quote.cents}")):
        engine.quote(desk())
    engine.quote(desk())
    assert heard == ["desk=12300"]
    subscription = engine.subscribe(lambda request, quote: heard.append("again"))
    subscription.close()
    engine.quote(desk())
    assert heard == ["desk=12300"]


def test_a_failing_listener_breaks_neither_the_quote_nor_the_others():
    engine = QuoteEngine(pricing_steps.standard())
    heard = []

    def broken(request: QuoteRequest, quote: Quote) -> None:
        raise RuntimeError("mail server down")

    engine.subscribe(broken)
    engine.subscribe(lambda request, quote: heard.append(quote.cents))
    assert engine.quote(desk()).cents == 12_300
    assert heard == [12_300]
    assert engine.failed_notifications == 1


def test_the_old_service_still_audits_and_mails():
    audit, mail = AuditLog(), SalesTeamMail()
    service = QuoteService(audit, mail)
    service.quote("dee", "sofa", 1, 90_000, False, None, False)
    service.quote("eve", "lamp", 1, 1_000, False, "SAVE5", False)
    assert audit.entries() == ["dee sofa x1 = 110700", "eve lamp x1 = 615"]
    assert mail.outbox() == ["Big quote for dee: 110700"]


def mentions(path: str) -> set[str]:
    """Identifiers, numbers and strings in a module, without its docstrings and comments."""
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    docstrings = {
        id(node.body[0].value)
        for node in ast.walk(tree)
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef))
        and node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant)
    }
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            found.add(node.id)
        elif isinstance(node, ast.Attribute):
            found.add(node.attr)
        elif isinstance(node, ast.arg):
            found.add(node.arg)
        elif isinstance(node, ast.alias):
            found.add(node.asname or node.name)
        elif isinstance(node, ast.Constant) and id(node) not in docstrings:
            found.add(str(node.value))
    return found


def test_structure_the_engine_knows_no_rule_and_no_listener():
    found = mentions("quote_engine.py")
    for forbidden in ("SAVE5", "vip", "express", "coupon", "AuditLog", "SalesTeamMail", "100000", "23", "audit", "mail"):
        assert not any(forbidden.lower() in word.lower() for word in found), (
            f"QuoteEngine should only run steps and notify listeners; found {forbidden}"
        )
