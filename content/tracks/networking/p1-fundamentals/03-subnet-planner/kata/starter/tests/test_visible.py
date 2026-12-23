from planner import facts, plan, smallest_prefix


def test_facts_of_a_26():
    found = facts("10.0.5.77/26")
    assert (found.network, found.broadcast, found.usable) == ("10.0.5.64/26", "10.0.5.127", 62)


def test_smallest_prefix():
    assert smallest_prefix(50) == 26


def test_an_office():
    assert plan("192.168.10.0/24", {"printers": 5, "phones": 100, "laptops": 50, "uplink": 2}) == {
        "phones": "192.168.10.0/25",
        "laptops": "192.168.10.128/26",
        "printers": "192.168.10.192/29",
        "uplink": "192.168.10.200/31",
    }
