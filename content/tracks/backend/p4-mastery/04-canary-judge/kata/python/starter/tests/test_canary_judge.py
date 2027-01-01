from canary_judge import judge
from legacy_orders import translate_order
from models import Decision, Order, OrderStatus, Thresholds, Verdict, Window


def test_a_healthy_canary_is_promoted():
    baseline, canary = Window(1_000, 10, [100, 120, 140]), Window(1_000, 11, [100, 125, 145])
    assert judge(baseline, canary, Thresholds(500, 0.01, 0.2)) == Verdict(Decision.PROMOTE)


def test_a_legacy_order_is_translated():
    record = {
        "ORD_ID": "A-1001  ",
        "CUST_NM": "ACME LTD            ",
        "STAT_CD": "C",
        "AMT": "000012345",
    }
    assert translate_order(record) == Order("A-1001", "ACME LTD", OrderStatus.CLOSED, 12_345)
