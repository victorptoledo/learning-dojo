from slimci import build_order, modified

PROD = {
    "stg_orders": {"checksum": "a1", "depends_on": [], "columns": {}},
    "fct_orders": {"checksum": "b1", "depends_on": ["stg_orders"], "columns": {}},
}


def test_a_changed_checksum_is_modified():
    pr = {**PROD, "stg_orders": {"checksum": "a2", "depends_on": [], "columns": {}}}
    assert modified(PROD, pr) == ["stg_orders"]


def test_descendants_are_built_after_their_parents():
    assert build_order(PROD, ["stg_orders"]) == ["stg_orders", "fct_orders"]
