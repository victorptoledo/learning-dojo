from dataclasses import FrozenInstanceError
from decimal import Decimal

import pytest
from fuel import FuelLog, Refill


def test_fields_are_normalised():
    refill = Refill("  Shell ", "10", 2)
    assert refill.station == "Shell"
    assert (refill.litres, refill.price) == (Decimal(10), Decimal(2))
    assert isinstance(refill.litres, Decimal)
    assert isinstance(refill.price, Decimal)


def test_a_refill_is_an_immutable_value():
    refill = Refill("Shell", "10", "2")
    with pytest.raises(FrozenInstanceError):
        refill.station = "BP"
    assert len({refill, Refill("Shell ", 10, 2)}) == 1


def test_a_blank_station_is_rejected():
    with pytest.raises(ValueError):
        Refill("  ", "10", "2")


@pytest.mark.parametrize(("litres", "price"), [("0", "2"), ("10", "0"), ("-1", "2"), (10, "-2")])
def test_amounts_must_be_above_zero(litres, price):
    with pytest.raises(ValueError):
        Refill("Shell", litres, price)


@pytest.mark.parametrize(("litres", "price"), [(10.5, "2"), ("10", 1.859)])
def test_floats_are_rejected(litres, price):
    with pytest.raises(TypeError):
        Refill("Shell", litres, price)


def test_the_cost_rounds_half_up():
    assert str(Refill("Shell", "1", "1.125").cost) == "1.13"
    assert str(Refill("Shell", "10", "1.859").cost) == "18.59"


def test_an_empty_log():
    log = FuelLog()
    assert log.refills == []
    assert len(log) == 0
    assert str(log.total_cost) == "0.00"


def test_the_total_and_the_order():
    log = FuelLog()
    first, second = Refill("Shell", "10", "1.859"), Refill("Repsol", 2, "1.50")
    log.add(first)
    log.add(second)
    assert log.refills == [first, second]
    assert len(log) == 2
    assert log.total_cost == Decimal("21.59")


def test_looking_for_a_station():
    log = FuelLog()
    log.add(Refill("Shell", "10", "2"))
    assert "Shell" in log
    assert "BP" not in log


def test_two_logs_do_not_share_refills():
    one, other = FuelLog(), FuelLog()
    one.add(Refill("Shell", "10", "2"))
    assert len(other) == 0
