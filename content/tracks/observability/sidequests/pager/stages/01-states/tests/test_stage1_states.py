from pager import Evaluator

PAY, CART = {"route": "/pay"}, {"route": "/cart"}


def play(evaluator, steps, name="Errors"):
    """(state, since) of the alerts after each (now, series)."""
    out = []
    for now, series in steps:
        out.append([(a["state"], a["since"]) for a in evaluator.evaluate({name: series}, now)])
    return out


def test_stage1_labels_and_order():
    rules = [
        {"name": "Zed", "labels": {"severity": "critical", "route": "all"}},
        {"name": "Errors"},
    ]
    alerts = Evaluator(rules).evaluate({"Zed": [PAY], "Errors": [PAY, CART]}, 5)
    assert alerts == [
        {"labels": {"alertname": "Errors", "route": "/cart"}, "state": "firing", "since": 5},
        {"labels": {"alertname": "Errors", "route": "/pay"}, "state": "firing", "since": 5},
        {
            "labels": {"alertname": "Zed", "route": "all", "severity": "critical"},
            "state": "firing",
            "since": 5,
        },
    ]


def test_stage1_waits_before_it_fires():
    evaluator = Evaluator([{"name": "Errors", "for": 120}])
    steps = [(0, [PAY]), (60, [PAY]), (120, [PAY]), (180, [PAY])]
    assert play(evaluator, steps) == [
        [("pending", 0)],
        [("pending", 0)],
        [("firing", 120)],
        [("firing", 120)],
    ]


def test_stage1_pending_disappears_and_starts_again():
    evaluator = Evaluator([{"name": "Errors", "for": 120}])
    steps = [(0, [PAY]), (60, []), (120, [PAY]), (180, [PAY]), (240, [PAY])]
    assert play(evaluator, steps) == [
        [("pending", 0)],
        [],
        [("pending", 120)],
        [("pending", 120)],
        [("firing", 240)],
    ]


def test_stage1_resolved_is_told_once():
    evaluator = Evaluator([{"name": "Errors"}])
    steps = [(0, [PAY]), (60, []), (120, []), (180, [PAY])]
    assert play(evaluator, steps) == [[("firing", 0)], [("resolved", 60)], [], [("firing", 180)]]


def test_stage1_keeps_firing_through_a_short_gap():
    evaluator = Evaluator([{"name": "Errors", "keep_firing_for": 120}])
    steps = [(0, [PAY]), (60, []), (120, [PAY]), (180, []), (240, []), (300, []), (360, [])]
    assert play(evaluator, steps) == [
        [("firing", 0)],
        [("firing", 0)],
        [("firing", 0)],
        [("firing", 0)],
        [("firing", 0)],
        [("resolved", 300)],
        [],
    ]


def test_stage1_series_are_independent():
    evaluator = Evaluator([{"name": "Errors", "for": 60}, {"name": "Slow"}])
    evaluator.evaluate({"Errors": [PAY]}, 0)
    alerts = evaluator.evaluate({"Errors": [PAY, CART], "Slow": [PAY]}, 60)
    assert [(a["labels"]["alertname"], a["labels"]["route"], a["state"]) for a in alerts] == [
        ("Errors", "/cart", "pending"),
        ("Errors", "/pay", "firing"),
        ("Slow", "/pay", "firing"),
    ]
    alerts = evaluator.evaluate({}, 120)
    assert [(a["labels"]["alertname"], a["state"]) for a in alerts] == [
        ("Errors", "resolved"),
        ("Slow", "resolved"),
    ]


def test_stage1_returned_alerts_are_not_changed_later():
    evaluator = Evaluator([{"name": "Errors", "for": 60}])
    first = evaluator.evaluate({"Errors": [PAY]}, 0)
    evaluator.evaluate({"Errors": [PAY]}, 60)
    assert first[0]["state"] == "pending"
