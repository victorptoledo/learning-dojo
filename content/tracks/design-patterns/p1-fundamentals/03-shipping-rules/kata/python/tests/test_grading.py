import ast
from collections.abc import Mapping
import inspect
import typing
from pathlib import Path

import pytest
import shipping_rules
from parcel import Parcel
from shipping_calculator import ShippingCalculator
from shipping_rules import built_in, express, freight, pickup, standard

LIGHT_PT = Parcel(1500, "PT")
HEAVY_ES = Parcel(3200, "ES", True)
FREIGHT = Parcel(45_000, "DE")


def calculator_class() -> ast.ClassDef:
    tree = ast.parse(Path("shipping_calculator.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "ShippingCalculator":
            return node
    pytest.fail("shipping_calculator.py should define the class ShippingCalculator")


def test_prices_do_not_change():
    calculator = ShippingCalculator()
    assert calculator.quote_cents("standard", LIGHT_PT) == 499
    assert calculator.quote_cents("standard", HEAVY_ES) == 499 + 300 + 700 + 300
    assert calculator.quote_cents("standard", Parcel(2000, "PT")) == 499
    assert calculator.quote_cents("standard", Parcel(2001, "PT")) == 499 + 150
    assert calculator.quote_cents("express", HEAVY_ES) == (1299 + 4 * 250) * 2 + 300
    assert calculator.quote_cents("pickup", LIGHT_PT) == 199
    assert calculator.quote_cents("freight", FREIGHT) == 4500 + 45 * 80
    with pytest.raises(ValueError):
        calculator.quote_cents("pickup", HEAVY_ES)
    with pytest.raises(ValueError):
        calculator.quote_cents("freight", LIGHT_PT)
    with pytest.raises(ValueError, match="^unknown shipping method: None$"):
        calculator.quote_cents(None, LIGHT_PT)


def test_every_built_in_rule_works_on_its_own():
    assert standard(Parcel(500, "FR")) == 499 + 700
    assert express(Parcel(1000, "PT")) == 1299 + 250
    assert pickup(LIGHT_PT) == 199
    assert freight(Parcel(30_000, "PT")) == 4500 + 30 * 80
    assert set(built_in()) == {"standard", "express", "pickup", "freight"}


def test_structure_a_shipping_rule_is_a_plain_function_of_a_parcel():
    assert isinstance(shipping_rules.ShippingRule, typing.TypeAliasType), (
        "shipping_rules should declare `type ShippingRule = Callable[[Parcel], int]`"
    )
    for name, rule in built_in().items():
        assert inspect.isfunction(rule), f"the {name} rule should be a plain function"
        assert len(inspect.signature(rule).parameters) == 1, f"the {name} rule takes one parcel"


def test_a_new_method_is_added_without_touching_the_calculator():
    def drone(parcel: Parcel) -> int:
        return 999 if parcel.grams <= 2000 else 10**9

    calculator = ShippingCalculator({"drone": drone, "standard": standard})
    assert calculator.quote_cents("drone", LIGHT_PT) == 999
    assert calculator.methods() == ["drone", "standard"]
    with pytest.raises(ValueError):
        calculator.quote_cents("express", LIGHT_PT)


def test_the_calculator_keeps_its_own_copy_of_the_rules():
    rules = {"standard": standard}
    calculator = ShippingCalculator(rules)
    rules["bike"] = lambda parcel: 350
    assert calculator.methods() == ["standard"]


def test_with_rule_returns_a_new_calculator_and_leaves_the_old_one_alone():
    base = ShippingCalculator()
    more = base.with_rule("bike", lambda parcel: 350)
    assert more.quote_cents("bike", LIGHT_PT) == 350
    assert more.methods() == ["bike", "express", "freight", "pickup", "standard"]
    assert "bike" not in base.methods()
    with pytest.raises(ValueError):
        base.quote_cents("bike", LIGHT_PT)


def test_cheapest_skips_methods_that_refuse_the_parcel():
    calculator = ShippingCalculator()
    assert calculator.cheapest(LIGHT_PT) == "pickup"
    assert calculator.cheapest(HEAVY_ES) == "standard"
    assert calculator.cheapest(FREIGHT) == "standard"
    with pytest.raises(ValueError):
        ShippingCalculator({"pickup": pickup}).cheapest(HEAVY_ES)
    tie = ShippingCalculator({"b": lambda parcel: 100, "a": lambda parcel: 100})
    assert tie.cheapest(LIGHT_PT) == "a", "ties go to the method name that sorts first"


def test_structure_the_calculator_has_no_branch_per_method():
    code = calculator_class()
    for node in ast.walk(code):
        assert not isinstance(node, ast.Match), "ShippingCalculator should look rules up, not match on names"
        if isinstance(node, ast.Compare):
            assert not any(isinstance(op, (ast.Eq, ast.NotEq)) for op in node.ops), (
                "ShippingCalculator should look rules up, not compare method names with =="
            )
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id != "isinstance", "no isinstance in ShippingCalculator"
    held = list(vars(ShippingCalculator()).values())
    assert len(held) == 1 and isinstance(held[0], Mapping), (
        "ShippingCalculator should hold only its mapping of rules"
    )
