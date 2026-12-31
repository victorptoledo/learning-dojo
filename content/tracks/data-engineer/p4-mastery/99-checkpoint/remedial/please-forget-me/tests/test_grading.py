import copy

import pytest
from forget import Step, Table, apply, plan

SHOP = [
    Table("customers", "id", "delete", personal=frozenset({"name", "mail"})),
    Table("products", "sku", "keep"),
    Table("orders", "id", "delete", {"customer": "customers", "product": "products"}, frozenset({"street"})),
    Table("invoices", "no", "keep", {"order": "orders"}),
    Table("comments", "id", "delete", {"customer": "customers", "answers": "comments"}, frozenset({"text"})),
    Table("clicks", "id", "mask", {"customer": "customers"}, frozenset({"ip"})),
    Table("votes", "id", "mask", {"comment": "comments"}),
]


def shop():
    return {
        "customers": [{"id": 1, "name": "Ada", "mail": "a@x", "city": "Rome"}, {"id": 2, "name": "Bob", "mail": "b@x", "city": "Oslo"}],
        "products": [{"sku": "TEA"}],
        "orders": [{"id": 10, "customer": 1, "product": "TEA", "street": "A"}, {"id": 11, "customer": 2, "product": "TEA", "street": "B"}],
        "invoices": [],
        "comments": [],
        "clicks": [],
        "votes": [],
    }


def text(steps):
    return " ".join(f"{s.action}:{s.table}:{s.key}" for s in steps)


def test_only_in_one_direction():
    steps = plan(SHOP, shop(), "customers", 1)
    assert text(steps) == "delete:orders:10 delete:customers:1"


def test_an_invoice_must_not_point_to_nothing():
    data = shop()
    data["invoices"] = [{"no": 5, "order": 10}, {"no": 6, "order": 11}]
    steps = plan(SHOP, data, "customers", 1)
    assert text(steps) == "mask:customers:1 mask:orders:10 keep:invoices:5"
    after = apply(SHOP, data, steps)
    assert after["customers"] == [{"id": 1, "name": None, "mail": None, "city": "Rome"}, data["customers"][1]]
    assert after["orders"] == [{"id": 10, "customer": 1, "product": "TEA", "street": None}, data["orders"][1]]
    assert after["invoices"] == data["invoices"]


def test_a_masked_row_holds_its_target_too():
    data = shop()
    data["clicks"] = [{"id": 1, "customer": 1, "ip": "1.2.3.4"}, {"id": 2, "customer": 2, "ip": "5.6.7.8"}]
    steps = plan(SHOP, data, "customers", 1)
    assert text(steps) == "delete:orders:10 mask:clicks:1 mask:customers:1"
    assert [row["ip"] for row in apply(SHOP, data, steps)["clicks"]] == [None, "5.6.7.8"]


def test_answers_go_first():
    data = shop()
    data["comments"] = [
        {"id": 1, "customer": 1, "answers": None, "text": "a"},
        {"id": 2, "customer": 2, "answers": 1, "text": "b"},
        {"id": 3, "customer": 2, "answers": 2, "text": "c"},
        {"id": 4, "customer": 2, "answers": None, "text": "d"},
    ]
    steps = plan(SHOP, data, "customers", 1)
    assert text(steps) == "delete:comments:3 delete:comments:2 delete:comments:1 delete:orders:10 delete:customers:1"
    assert [row["id"] for row in apply(SHOP, data, steps)["comments"]] == [4]


def test_from_row_to_row():
    data = shop()
    data["comments"] = [
        {"id": 1, "customer": 1, "answers": None, "text": "a"},
        {"id": 2, "customer": 2, "answers": 1, "text": "b"},
        {"id": 3, "customer": 2, "answers": 1, "text": "c"},
    ]
    data["votes"] = [{"id": 9, "comment": 2}]
    steps = plan(SHOP, data, "customers", 1)
    assert text(steps) == "delete:comments:3 delete:orders:10 mask:comments:1 mask:comments:2 mask:customers:1 keep:votes:9"


def test_another_start():
    data = shop()
    assert plan(SHOP, data, "orders", 11) == [Step("delete", "orders", 11)]
    assert text(plan(SHOP, data, "products", "TEA")) == "delete:orders:10 delete:orders:11 keep:products:TEA"


def test_the_old_data_stays():
    data = shop()
    before = copy.deepcopy(data)
    after = apply(SHOP, data, plan(SHOP, data, "customers", 1))
    after["products"][0]["sku"] = "x"
    after["customers"].clear()
    assert data == before


def test_unknown():
    for table, key in [("customers", 9), ("people", 1)]:
        with pytest.raises(KeyError):
            plan(SHOP, shop(), table, key)
