"""Characterisation tests: they pin today's prices, so they pass before and after the
refactoring. Keep them green while you move the code."""

import pytest
from parcel import Parcel
from shipping_calculator import ShippingCalculator

calculator = ShippingCalculator()


def test_standard_adds_per_started_kilo_above_two_and_abroad():
    assert calculator.quote_cents("standard", Parcel(1500, "PT")) == 499
    assert calculator.quote_cents("standard", Parcel(3200, "ES")) == 499 + 2 * 150 + 700


def test_express_doubles_abroad_and_fragile_costs_extra():
    assert calculator.quote_cents("express", Parcel(1200, "PT", True)) == 1299 + 2 * 250 + 300
    assert calculator.quote_cents("express", Parcel(800, "FR")) == (1299 + 250) * 2


def test_pickup_and_freight_have_limits():
    assert calculator.quote_cents("pickup", Parcel(9000, "PT", True)) == 199
    with pytest.raises(ValueError):
        calculator.quote_cents("pickup", Parcel(12_000, "PT"))
    assert calculator.quote_cents("freight", Parcel(30_500, "DE")) == 4500 + 31 * 80


def test_unknown_methods_are_refused():
    with pytest.raises(ValueError, match="unknown shipping method: teleport"):
        calculator.quote_cents("teleport", Parcel(100, "PT"))
