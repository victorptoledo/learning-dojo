from forget import Step, Table, apply, plan

TABLES = [
    Table("customers", "id", "delete", personal=frozenset({"name"})),
    Table("notes", "id", "delete", links={"customer": "customers"}),
]


def test_a_customer_with_a_note():
    data = {"customers": [{"id": 1, "name": "Ada"}, {"id": 2, "name": "Bob"}], "notes": [{"id": 7, "customer": 1}]}
    steps = plan(TABLES, data, "customers", 1)
    assert steps == [Step("delete", "notes", 7), Step("delete", "customers", 1)]
    assert apply(TABLES, data, steps) == {"customers": [{"id": 2, "name": "Bob"}], "notes": []}
