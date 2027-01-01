import inspect
from decimal import Decimal

import pytest
from grading_graph import scan
from shop.app import place_order
from shop.application.place_order import PlaceOrder
from shop.domain.exchange_rates import ExchangeRates
from shop.domain.order import Order, OrderLine
from shop.domain.price_converter import PriceConverter
from shop.infra.fx_api_client import FxApiClient
from shop.infra.fx_api_rates import FxApiRates
from shop.infra.order_table import OrderRow, OrderTable


class Rates:
    """Fake rates: always the same answer, and a list of what was asked."""

    def __init__(self, rate: str) -> None:
        self.rate = Decimal(rate)
        self.asked: list[str] = []

    def to_euro(self, currency: str) -> Decimal:
        self.asked.append(currency)
        return self.rate


def test_structure_the_domain_uses_nothing_from_application_or_infra():
    graph = scan("shop")
    assert "shop.domain.price_converter" in graph, "the scan found no shop modules"
    bad = [
        f"{module} -> {used}"
        for module, uses in graph.items()
        if module.startswith("shop.domain")
        for used in uses
        if used.startswith(("shop.infra", "shop.application"))
    ]
    assert sorted(bad) == [], "the domain still uses application or infra"


def test_structure_exchange_rates_is_a_port_in_the_domain():
    is_protocol = getattr(ExchangeRates, "_is_protocol", False)
    assert is_protocol or inspect.isabstract(ExchangeRates), "ExchangeRates should be a Protocol"


def test_converts_with_the_rates_it_is_given():
    rates = Rates("1.5")
    assert PriceConverter(rates).to_euro_cents(1000, "CHF") == 1500
    assert rates.asked == ["CHF"]


def test_rounds_half_even_to_whole_cents():
    converter = PriceConverter(Rates("0.17"))
    assert converter.to_euro_cents(250, "BRL") == 42
    assert converter.to_euro_cents(150, "BRL") == 26


def test_euro_is_never_looked_up():
    rates = Rates("2")
    assert PriceConverter(rates).to_euro_cents(999, "EUR") == 999
    assert rates.asked == []


def test_the_adapter_asks_the_client_for_the_pair_to_euro():
    rates = FxApiRates(FxApiClient())
    assert rates.to_euro("GBP") == Decimal("1.17")
    with pytest.raises(ValueError):
        rates.to_euro("JPY")


def test_place_order_stores_the_row_and_returns_euros():
    table = OrderTable()
    use_case = PlaceOrder(table, PriceConverter(Rates("2")))
    order = Order("o-7", "USD", (OrderLine("pen", 3, 150), OrderLine("ink", 1, 400)))
    assert use_case.place(order) == 1700
    assert table.all() == [OrderRow("o-7", 2, 1700)]


def test_the_app_wires_the_real_client():
    table = OrderTable()
    assert place_order(table).place(Order("o-8", "GBP", (OrderLine("map", 1, 1000),))) == 1170
    row = table.find("o-8")
    assert row is not None and row.total_euro_cents == 1170
