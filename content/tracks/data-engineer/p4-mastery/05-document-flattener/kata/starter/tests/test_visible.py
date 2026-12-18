from flatten import flatten


def test_a_nested_object_becomes_path_columns():
    table = flatten([{"_id": "c1", "name": "Ana", "address": {"city": "Recife"}}], "customers")["customers"]
    assert table.columns == [("_id", "string"), ("address.city", "string"), ("name", "string")]
    assert table.rows == [("c1", "Recife", "Ana")]


def test_an_array_of_objects_becomes_a_child_table():
    tables = flatten([{"_id": "o1", "items": [{"sku": "A"}, {"sku": "B"}]}], "orders")
    assert tables["orders__items"].rows == [("o1", 0, "A"), ("o1", 1, "B")]
