import pytest

from flatten import Table, flatten

ORDERS = [
    {
        "_id": "o1",
        "customer": {"name": "Ana", "address": {"city": "Recife", "zip": "50000"}},
        "total": 30,
        "paid": True,
        "items": [{"sku": "A", "qty": 1, "price": 10}, {"sku": "B", "qty": 2, "price": 10}],
        "tags": ["gift", "express"],
    },
    {
        "_id": "o2",
        "customer": {"name": "Bo"},
        "total": 12.5,
        "paid": False,
        "items": [{"sku": "A", "qty": 1, "price": "12.50", "options": [{"k": "color", "v": "red"}]}],
        "tags": [],
        "coupon": None,
    },
]


def test_root_table_with_path_columns_sorted_after_the_key():
    orders = flatten(ORDERS, "orders")["orders"]
    assert orders.columns == [
        ("_id", "string"),
        ("coupon", "null"),
        ("customer.address.city", "string"),
        ("customer.address.zip", "string"),
        ("customer.name", "string"),
        ("paid", "bool"),
        ("total", "float"),
    ]
    assert orders.rows == [
        ("o1", None, "Recife", "50000", "Ana", True, 30.0),
        ("o2", None, None, None, "Bo", False, 12.5),
    ]
    assert orders.widened == ["total"]


def test_arrays_of_objects_become_child_tables_with_parent_and_position():
    items = flatten(ORDERS, "orders")["orders__items"]
    assert items.columns == [("_parent_id", "string"), ("_index", "int"), ("price", "string"), ("qty", "int"), ("sku", "string")]
    assert items.rows == [("o1", 0, "10", 1, "A"), ("o1", 1, "10", 2, "B"), ("o2", 0, "12.50", 1, "A")]
    assert items.widened == ["price"]


def test_grandchildren_point_at_the_child_row():
    options = flatten(ORDERS, "orders")["orders__items__options"]
    assert options.columns == [("_parent_id", "string"), ("_index", "int"), ("k", "string"), ("v", "string")]
    assert options.rows == [("o2.0", 0, "color", "red")]


def test_arrays_of_scalars_use_a_value_column_and_tables_come_in_order_of_appearance():
    tables = flatten(ORDERS, "orders")
    assert list(tables) == ["orders", "orders__items", "orders__tags", "orders__items__options"]
    assert tables["orders__tags"].rows == [("o1", 0, "gift"), ("o1", 1, "express")]
    assert tables["orders__tags"].columns == [("_parent_id", "string"), ("_index", "int"), ("value", "string")]


def test_widening_rules():
    docs = [
        {"_id": 1, "a": 1, "b": True, "c": 1, "d": None, "e": 1.5},
        {"_id": 2, "a": 2.5, "b": 1, "c": "x", "d": None, "e": None},
        {"_id": 3, "b": False, "c": 2.0},
    ]
    table = flatten(docs, "t")["t"]
    assert table.columns == [("_id", "int"), ("a", "float"), ("b", "string"), ("c", "string"), ("d", "null"), ("e", "float")]
    assert table.rows == [
        (1, 1.0, "true", "1", None, 1.5),
        (2, 2.5, "1", "x", None, None),
        (3, None, "false", "2.0", None, None),
    ]
    assert table.widened == ["a", "b", "c"]


def test_nested_paths_inside_child_rows_and_empty_objects():
    docs = [{"_id": "p", "meta": {}, "lines": [{"product": {"id": 7, "dims": {"w": 2}}}]}]
    tables = flatten(docs, "x")
    assert tables["x"].columns == [("_id", "string")]
    assert tables["x__lines"].columns == [("_parent_id", "string"), ("_index", "int"), ("product.dims.w", "int"), ("product.id", "int")]
    assert tables["x__lines"].rows == [("p", 0, 2, 7)]


def test_a_child_table_exists_only_when_an_element_was_seen():
    tables = flatten([{"_id": 1, "items": []}, {"_id": 2, "items": []}], "c")
    assert list(tables) == ["c"]


def test_every_document_needs_an_id():
    with pytest.raises(ValueError):
        flatten([{"_id": 1}, {"name": "no id"}], "c")


def test_an_empty_collection_gives_an_empty_root_table():
    assert flatten([], "empty") == {"empty": Table("empty", [("_id", "null")], [], [])}
