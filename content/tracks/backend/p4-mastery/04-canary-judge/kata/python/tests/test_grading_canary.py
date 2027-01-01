import pytest
from canary_judge import judge, p99
from legacy_orders import translate_order
from models import (
    Decision,
    LegacyDataError,
    Order,
    OrderStatus,
    Thresholds,
    Verdict,
    Window,
)
from rollout_controller import RolloutController

THRESHOLDS = Thresholds(500, 0.01, 0.2)
ONE_TO_100 = range(1, 101)
PROMOTE = Verdict(Decision.PROMOTE)
HOLD = Verdict(Decision.HOLD, ("not enough traffic",))
ROLLBACK = Verdict(Decision.ROLLBACK, ("error rate 9.00% vs 1.00%",))


# The judge


@pytest.mark.parametrize(
    ("latencies", "expected"),
    [
        (range(1, 101), 99),
        (range(1, 201), 198),
        (range(1, 102), 100),
        ([7], 7),
        ([10, 1, 5], 10),
        ([], 0),
    ],
)
def test_p99_is_the_nearest_rank(latencies, expected):
    assert p99(list(latencies)) == expected


def test_p99_does_not_reorder_the_list_of_the_caller():
    latencies = [30, 10, 20]
    p99(latencies)
    assert latencies == [30, 10, 20]


def test_too_little_traffic_on_either_side_means_hold():
    plenty, little = Window(1_000, 0, ONE_TO_100), Window(499, 400, ONE_TO_100)
    assert judge(plenty, little, THRESHOLDS) == HOLD
    assert judge(little, plenty, THRESHOLDS) == HOLD
    enough = Window(500, 0, ONE_TO_100)
    assert judge(enough, enough, THRESHOLDS) == PROMOTE


def test_the_error_rate_is_compared_with_the_baseline_and_not_with_zero():
    baseline = Window(1_000, 50, ONE_TO_100)
    assert judge(baseline, Window(1_000, 60, ONE_TO_100), THRESHOLDS) == PROMOTE
    worse = judge(baseline, Window(1_000, 61, ONE_TO_100), THRESHOLDS)
    assert worse == Verdict(Decision.ROLLBACK, ("error rate 6.10% vs 5.00%",))


def test_the_p99_may_grow_only_by_the_allowed_fraction():
    baseline = Window(1_000, 0, [i * 3 for i in ONE_TO_100])  # p99 297

    def with_p99(latency):
        return Window(1_000, 0, [latency if i >= 99 else i * 3 for i in ONE_TO_100])

    assert judge(baseline, with_p99(356), THRESHOLDS) == PROMOTE
    slow = Verdict(Decision.ROLLBACK, ("p99 latency 357 ms vs 297 ms",))
    assert judge(baseline, with_p99(357), THRESHOLDS) == slow


def test_every_reason_is_reported():
    bad = Window(1_000, 100, [i * 10 for i in ONE_TO_100])
    assert judge(Window(1_000, 0, ONE_TO_100), bad, THRESHOLDS) == Verdict(
        Decision.ROLLBACK, ("error rate 10.00% vs 0.00%", "p99 latency 990 ms vs 99 ms")
    )


def test_impossible_counts_are_rejected():
    fine = Window(1_000, 0, [1])
    for baseline, canary in (fine, Window(10, 11, [1])), (Window(10, -1, [1]), fine):
        with pytest.raises(ValueError):  # noqa: PT011
            judge(baseline, canary, THRESHOLDS)


# The rollout


def test_promotions_walk_the_steps_and_stop_at_100():
    rollout = RolloutController([1, 5, 25, 50, 100])
    assert (rollout.percent, rollout.finished) == (0, False)
    verdicts = [PROMOTE, PROMOTE, HOLD, PROMOTE, PROMOTE]
    assert [rollout.apply(verdict) for verdict in verdicts] == [1, 5, 5, 25, 50]
    assert not rollout.finished
    assert rollout.apply(PROMOTE) == 100
    assert rollout.finished
    assert rollout.apply(PROMOTE) == 100


def test_a_rollback_goes_to_zero_and_blocks_promotion_until_reset():
    rollout = RolloutController([10, 100])
    rollout.apply(PROMOTE)
    assert rollout.apply(ROLLBACK) == 0
    with pytest.raises(RuntimeError):
        rollout.apply(PROMOTE)
    assert rollout.apply(HOLD) == 0
    rollout.reset()
    assert rollout.apply(PROMOTE) == 10


@pytest.mark.parametrize(
    "steps", [[], [5, 50], [5, 5, 100], [50, 10, 100], [0, 100], [50, 150, 100], [-5, 100]]
)
def test_the_plan_must_make_sense(steps):
    with pytest.raises(ValueError):  # noqa: PT011
        RolloutController(steps)


def test_the_controller_keeps_its_own_plan():
    steps = [50, 100]
    rollout = RolloutController(steps)
    steps[0] = 99
    assert rollout.apply(PROMOTE) == 50


# The translator


def legacy(**changes):
    return {
        "ORD_ID": "  B-7 ",
        "CUST_NM": "Umbrella Corp       ",
        "STAT_CD": "A",
        "AMT": "000000500",
    } | changes


def assert_rejected(record, field):
    with pytest.raises(LegacyDataError, match=field):
        translate_order(record)


def test_every_status_code_has_a_meaning():
    statuses = [translate_order(legacy(STAT_CD=code)).status for code in "ACX"]
    assert statuses == [OrderStatus.OPEN, OrderStatus.CLOSED, OrderStatus.CANCELLED]
    assert_rejected(legacy(STAT_CD="Z"), "STAT_CD")


def test_amounts_are_nine_digits_of_cents_with_a_trailing_minus_for_refunds():
    assert translate_order(legacy()) == Order("B-7", "Umbrella Corp", OrderStatus.OPEN, 500)
    assert translate_order(legacy(AMT="000000500-")).total_cents == -500
    assert translate_order(legacy(AMT="000000000")).total_cents == 0


@pytest.mark.parametrize("amount", ["12.50", "-000000500", "00000050", "0000000500", "000000500\n"])
def test_malformed_amounts_are_rejected(amount):
    assert_rejected(legacy(AMT=amount), "AMT")


@pytest.mark.parametrize("field", ["ORD_ID", "CUST_NM", "STAT_CD", "AMT"])
def test_a_missing_or_blank_field_is_named(field):
    record = legacy()
    del record[field]
    assert_rejected(record, field)
    assert_rejected(legacy(**{field: "      "}), field)
