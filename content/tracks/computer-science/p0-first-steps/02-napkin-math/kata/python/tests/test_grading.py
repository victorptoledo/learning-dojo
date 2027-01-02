import pytest

from latency import LATENCY_NS, bottleneck, cost_ns, human


def test_cost_adds_count_times_latency():
    assert cost_ns([("ram", 10)]) == pytest.approx(1_000)
    assert cost_ns([("l1", 3), ("l2", 2), ("l3", 1)]) == pytest.approx(3 + 8 + 15)
    assert cost_ns([("cpu_cycle", 10)]) == pytest.approx(3)


def test_repeated_operations_add_up():
    assert cost_ns([("disk_seek", 1), ("ram", 1), ("disk_seek", 2)]) == pytest.approx(
        30_000_100
    )


def test_an_empty_plan_costs_nothing():
    assert cost_ns([]) == 0
    assert cost_ns([("transatlantic_round_trip", 0)]) == 0


def test_cost_rejects_unknown_operations_and_negative_counts():
    with pytest.raises(ValueError):
        cost_ns([("quantum_leap", 1)])
    with pytest.raises(ValueError):
        cost_ns([("ram", -1)])


def test_the_table_is_unchanged():
    assert LATENCY_NS["ram"] == 100
    assert LATENCY_NS["dc_round_trip"] == 500_000


@pytest.mark.parametrize(
    ("ns", "text"),
    [
        (0, "0 ns"),
        (0.3, "0.3 ns"),
        (1, "1 ns"),
        (15, "15 ns"),
        (999, "999 ns"),
        (999.7, "1 µs"),
        (1_000, "1 µs"),
        (1_500, "1.5 µs"),
        (123_456, "123 µs"),
        (999_700, "1 ms"),
        (2_000_000, "2 ms"),
        (150_000_000, "150 ms"),
        (1_234_567_890, "1.23 s"),
        (61_000_000_000, "61 s"),
        (12_345_000_000_000, "12300 s"),
    ],
)
def test_human_units(ns, text):
    assert human(ns) == text


def test_human_rejects_negative_durations():
    with pytest.raises(ValueError):
        human(-1)


def test_the_bottleneck_and_its_share():
    operation, share = bottleneck([("dc_round_trip", 200), ("ram", 5_000)])
    assert operation == "dc_round_trip"
    assert share == pytest.approx(100_000_000 / 100_500_000)


def test_the_bottleneck_adds_repeats():
    plan = [("ssd_read_4k", 3), ("dc_round_trip", 1), ("ssd_read_4k", 3)]
    operation, share = bottleneck(plan)
    assert operation == "ssd_read_4k"
    assert share == pytest.approx(600_000 / 1_100_000)


def test_on_a_tie_the_first_operation_wins():
    assert bottleneck([("l2", 25), ("ram", 1)]) == ("l2", pytest.approx(0.5))
    assert bottleneck([("ram", 1), ("l2", 25)]) == ("ram", pytest.approx(0.5))


def test_a_plan_that_costs_nothing_has_no_bottleneck():
    with pytest.raises(ValueError):
        bottleneck([])
    with pytest.raises(ValueError):
        bottleneck([("ram", 0)])


def test_n_plus_one_versus_one_query():
    many = cost_ns([("dc_round_trip", 200)])
    one = cost_ns([("dc_round_trip", 1), ("ram", 200)])
    assert human(many) == "100 ms"
    assert human(one) == "520 µs"
    assert many / one > 100
