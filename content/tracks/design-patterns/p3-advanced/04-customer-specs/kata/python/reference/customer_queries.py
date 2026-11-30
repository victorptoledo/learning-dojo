"""The SQL interpreter of a CustomerSpec: values always travel as parameters."""

from dataclasses import dataclass
from typing import assert_never

from customer_spec import And, CustomerSpec, InCountry, IsActive, MinOrders, Not, Or


@dataclass(frozen=True)
class SqlWhere:
    """A WHERE clause with ? placeholders and the values that go in them, in order."""

    clause: str
    params: tuple[object, ...]


def where(spec: CustomerSpec) -> SqlWhere:
    params: list[object] = []
    clause = _render(spec, params)
    return SqlWhere(clause, tuple(params))


def _render(spec: CustomerSpec, params: list[object]) -> str:
    match spec:
        case IsActive():
            return "active = TRUE"
        case InCountry(country):
            params.append(country)
            return "country = ?"
        case MinOrders(count):
            params.append(count)
            return "orders >= ?"
        case And(left, right):
            return f"({_render(left, params)} AND {_render(right, params)})"
        case Or(left, right):
            return f"({_render(left, params)} OR {_render(right, params)})"
        case Not(inner):
            return f"NOT {_wrap(_render(inner, params))}"
        case other:
            assert_never(other)  # type: ignore[arg-type]


def _wrap(clause: str) -> str:
    return clause if clause.startswith("(") else f"({clause})"
