import copy

import pytest

from slimci import breaking, build_order, ci_plan, modified


def model(checksum, deps=(), columns=None, contract=False):
    return {"checksum": checksum, "depends_on": list(deps), "columns": columns or {}, "contract": contract}


PROD = {
    "stg_orders": model("a1", ["raw.orders"], {"order_id": "int", "amount": "int"}),
    "stg_customers": model("b1", ["raw.customers"], {"customer_id": "int"}),
    "int_order_totals": model("c1", ["stg_orders"]),
    "fct_orders": model("d1", ["int_order_totals", "stg_customers"],
                        {"order_id": "int", "amount": "int", "customer_id": "int"}, contract=True),
    "dim_customers": model("e1", ["stg_customers"], {"customer_id": "int", "name": "string"}, contract=True),
    "rpt_revenue": model("f1", ["fct_orders"]),
}


def pr_with(**changes):
    pr = copy.deepcopy(PROD)
    for name, value in changes.items():
        if value is None:
            del pr[name]
        else:
            pr[name] = value
    return pr


def test_modified_means_new_or_changed_checksum():
    pr = pr_with(stg_orders=model("a2", ["raw.orders"]), fct_new=model("n1", ["stg_orders"]))
    assert modified(PROD, pr) == ["fct_new", "stg_orders"]
    assert modified(PROD, copy.deepcopy(PROD)) == []


def test_build_order_includes_every_descendant_in_dependency_order():
    assert build_order(PROD, ["stg_orders"]) == ["stg_orders", "int_order_totals", "fct_orders", "rpt_revenue"]
    assert build_order(PROD, ["stg_customers"]) == ["stg_customers", "dim_customers", "fct_orders", "rpt_revenue"]


def test_ties_are_alphabetical_and_selection_of_nothing_builds_nothing():
    assert build_order(PROD, ["stg_orders", "stg_customers"]) == [
        "stg_customers", "dim_customers", "stg_orders", "int_order_totals", "fct_orders", "rpt_revenue",
    ]
    assert build_order(PROD, []) == []


def test_a_cycle_is_an_error_even_outside_the_selection():
    pr = pr_with(a=model("1", ["b"]), b=model("2", ["a"]))
    with pytest.raises(ValueError):
        build_order(pr, ["stg_orders"])


def test_breaking_changes_only_count_for_contracted_models():
    pr = pr_with(
        fct_orders=model("d2", ["int_order_totals", "stg_customers"],
                         {"order_id": "int", "amount": "decimal", "customer_id": "int", "channel": "string"}, True),
        dim_customers=model("e2", ["stg_customers"], {"customer_id": "int"}, True),
        stg_orders=model("a2", ["raw.orders"], {"order_id": "int"}),
    )
    assert breaking(PROD, pr) == [
        "dim_customers: column name removed",
        "fct_orders: column amount changed from int to decimal",
    ]


def test_removing_a_contracted_model_is_breaking():
    assert breaking(PROD, pr_with(dim_customers=None, rpt_revenue=None)) == ["dim_customers: model removed"]


def test_the_plan_builds_defers_and_reports():
    pr = pr_with(int_order_totals=model("c2", ["stg_orders"]))
    assert ci_plan(PROD, pr) == {
        "build": ["int_order_totals", "fct_orders", "rpt_revenue"],
        "defer": ["stg_customers", "stg_orders"],
        "breaking": [],
        "ok": True,
    }


def test_a_plan_with_a_breaking_change_is_not_ok():
    pr = pr_with(dim_customers=model("e2", ["stg_customers"], {"customer_id": "string", "name": "string"}, True))
    plan = ci_plan(PROD, pr)
    assert plan["build"] == ["dim_customers"]
    assert plan["defer"] == ["stg_customers"]
    assert plan["breaking"] == ["dim_customers: column customer_id changed from int to string"]
    assert plan["ok"] is False


def test_nothing_changed_nothing_to_do():
    assert ci_plan(PROD, copy.deepcopy(PROD)) == {"build": [], "defer": [], "breaking": [], "ok": True}
