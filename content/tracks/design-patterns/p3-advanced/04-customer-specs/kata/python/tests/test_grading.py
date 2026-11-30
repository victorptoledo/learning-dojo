import ast
import dataclasses
from pathlib import Path

from customer import Customer
from customer_queries import SqlWhere, where
from customer_repository import CustomerRepository
from customer_spec import And, CustomerSpec, InCountry, IsActive, MinOrders, Not, Or, active, in_country, min_orders

ANA = Customer("ana", "PT", True, 12)
BO = Customer("bo", "PT", True, 0)
CY = Customer("cy", "ES", True, 3)
DEE = Customer("dee", "PT", False, 40)
EVA = Customer("eva", "FR", False, 0)

repository = CustomerRepository([ANA, BO, CY, DEE, EVA])


def module(path: str) -> ast.Module:
    return ast.parse(Path(path).read_text(encoding="utf-8"))


def test_the_old_finders_answer_as_before():
    assert repository.find_active() == [ANA, BO, CY]
    assert repository.find_active_in_country("ES") == [CY]
    assert repository.find_loyal_in_country("PT", 1) == [ANA]
    assert repository.find_dormant() == [BO, DEE, EVA]
    assert repository.count_active_outside("PT") == 1
    assert repository.count_active_outside("IT") == 3


def test_specs_combine_without_new_finders():
    assert repository.find_all(min_orders(3)) == [ANA, CY, DEE]
    assert repository.find_all(~active()) == [DEE, EVA]
    assert repository.find_all(in_country("ES") | min_orders(10)) == [ANA, CY, DEE]
    assert repository.count(in_country("PT") & min_orders(10)) == 2
    assert repository.find_all(active() & ~active()) == []


def test_combinators_build_plain_values():
    assert active() & in_country("PT") == And(IsActive(), InCountry("PT"))
    assert min_orders(2) | ~active() == Or(MinOrders(2), Not(IsActive()))
    assert Not(InCountry("FR")).is_satisfied_by(ANA)


def test_sql_uses_placeholders_and_keeps_parameter_order():
    assert where(active()) == SqlWhere("active = TRUE", ())
    assert where(active() & in_country("PT")) == SqlWhere("(active = TRUE AND country = ?)", ("PT",))
    assert where(active() & in_country("PT") & min_orders(10)) == SqlWhere(
        "((active = TRUE AND country = ?) AND orders >= ?)", ("PT", 10)
    )
    assert where(~active() | ~min_orders(1)) == SqlWhere("(NOT (active = TRUE) OR NOT (orders >= ?))", (1,))
    assert where(~(in_country("ES") | min_orders(5))) == SqlWhere("NOT (country = ? OR orders >= ?)", ("ES", 5))


def test_hostile_values_stay_out_of_the_sql_text():
    evil = "x' OR '1'='1"
    sql = where(in_country(evil))
    assert sql.clause == "country = ?"
    assert sql.params == (evil,)


def test_structure_the_spec_is_a_closed_family_of_frozen_dataclasses():
    family = {cls.__name__ for cls in CustomerSpec.__subclasses__()}
    assert family == {"IsActive", "InCountry", "MinOrders", "And", "Or", "Not"}, (
        "exactly the six specs should subclass CustomerSpec"
    )
    for cls in [*CustomerSpec.__subclasses__(), SqlWhere]:
        assert dataclasses.is_dataclass(cls) and cls.__dataclass_params__.frozen, f"{cls.__name__} should be a frozen dataclass"


def test_structure_conditions_live_only_in_the_specs():
    for node in ast.walk(module("customer_repository.py")):
        assert not isinstance(node, (ast.For, ast.While, ast.If)), (
            "CustomerRepository should express every finder as a spec; found a loop or an if"
        )
        assert not (isinstance(node, ast.Attribute) and node.attr in ("active", "country", "orders")), (
            f"CustomerRepository should express every finder as a spec; found .{getattr(node, 'attr', '')}"
        )
    for path in ("customer_spec.py", "customer_queries.py"):
        tree = module(path)
        assert any(isinstance(node, ast.Match) for node in ast.walk(tree)), f"{path}: match on the spec's class"
        assert not any(isinstance(node, ast.Name) and node.id == "isinstance" for node in ast.walk(tree)), (
            f"{path}: use match over the specs instead of isinstance"
        )
    assert "'" not in Path("customer_queries.py").read_text(encoding="utf-8"), (
        "values must never be quoted into the SQL text"
    )
