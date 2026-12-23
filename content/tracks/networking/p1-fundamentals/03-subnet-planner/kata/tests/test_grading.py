import pytest

from planner import Facts, facts, free, plan, smallest_prefix, summary


def test_every_fact():
    assert facts("10.0.5.77/26") == Facts(
        "10.0.5.64/26", "255.255.255.192", "10.0.5.127", "10.0.5.65", "10.0.5.126", 62
    )
    assert facts("172.16.0.0/12").usable == 2**20 - 2


def test_point_to_point_and_single_hosts():
    link = facts("10.0.0.5/31")
    assert (link.network, link.first, link.last, link.broadcast, link.usable) == (
        "10.0.0.4/31", "10.0.0.4", "10.0.0.5", None, 2)
    host = facts("10.0.0.5/32")
    assert (host.first, host.last, host.broadcast, host.usable) == ("10.0.0.5", "10.0.0.5", None, 1)


@pytest.mark.parametrize(("hosts", "prefix"), [
    (1, 32), (2, 31), (3, 29), (6, 29), (7, 28), (14, 28), (15, 27), (62, 26), (63, 25),
    (126, 25), (127, 24), (254, 24), (255, 23), (2**32 - 2, 0),
])
def test_smallest_prefix_at_the_edges(hosts, prefix):
    assert smallest_prefix(hosts) == prefix


@pytest.mark.parametrize("hosts", [0, -3, 2**32 - 1])
def test_impossible_sizes(hosts):
    with pytest.raises(ValueError):
        smallest_prefix(hosts)


def test_largest_first_then_by_name():
    result = plan("10.0.0.0/22", {"b": 100, "tiny": 1, "a": 120, "big": 300})
    assert list(result.items()) == [
        ("big", "10.0.0.0/23"), ("a", "10.0.2.0/25"), ("b", "10.0.2.128/25"), ("tiny", "10.0.3.0/32"),
    ]


def test_a_block_filled_to_the_last_address():
    assert plan("10.0.0.0/30", {"x": 2, "y": 2}) == {"x": "10.0.0.0/31", "y": "10.0.0.2/31"}
    assert plan("10.0.0.0/24", {}) == {}


def test_the_subnet_that_does_not_fit_is_named():
    with pytest.raises(ValueError, match="guests"):
        plan("10.0.0.0/24", {"staff": 200, "guests": 20})


def test_the_block_must_be_a_network():
    with pytest.raises(ValueError):
        plan("10.0.0.7/24", {"a": 1})


def test_free_space_in_the_fewest_blocks():
    assert free("10.0.0.0/24", ["10.0.0.64/26"]) == ["10.0.0.0/26", "10.0.0.128/25"]
    assert free("10.0.0.0/24", ["10.0.0.200/31", "10.0.0.0/25"]) == [
        "10.0.0.128/26", "10.0.0.192/29", "10.0.0.202/31", "10.0.0.204/30", "10.0.0.208/28", "10.0.0.224/27",
    ]
    assert free("10.0.0.0/24", []) == ["10.0.0.0/24"]
    assert free("10.0.0.0/24", ["10.0.0.0/24"]) == []


@pytest.mark.parametrize("used", [
    ["10.0.1.0/26"], ["10.0.0.0/26", "10.0.0.32/27"], ["10.0.0.0/23"], ["10.0.0.0/26", "10.0.0.0/26"],
])
def test_free_refuses_what_is_outside_or_overlaps(used):
    with pytest.raises(ValueError):
        free("10.0.0.0/24", used)


def test_plan_and_free_agree():
    used = list(plan("10.8.0.0/20", {"a": 500, "b": 60, "c": 2, "d": 900}).values())
    left = free("10.8.0.0/20", used)
    total = sum(2 ** (32 - int(cidr.split("/")[1])) for cidr in used + left)
    assert total == 2**12


@pytest.mark.parametrize(("cidrs", "expected"), [
    (["10.1.0.0/24", "10.1.3.0/24"], "10.1.0.0/22"),
    (["10.1.4.0/24"], "10.1.4.0/24"),
    (["10.1.7.0/24", "10.1.8.0/24"], "10.1.0.0/20"),
    (["10.0.0.0/9", "10.200.0.0/16"], "10.0.0.0/8"),
    (["10.0.0.0/8", "192.168.0.0/16"], "0.0.0.0/0"),
])
def test_summary(cidrs, expected):
    assert summary(cidrs) == expected


def test_nothing_to_summarise():
    with pytest.raises(ValueError):
        summary([])
