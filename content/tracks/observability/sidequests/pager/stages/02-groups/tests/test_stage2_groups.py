from pager import Notifier


def alert(name, state="firing", service="shop"):
    return {"labels": {"alertname": name, "service": service}, "state": state, "since": 0}


def names(messages):
    """(names firing, names resolved) of each message."""
    return [tuple([x["alertname"] for x in m[part]] for part in ("firing", "resolved")) for m in messages]


def notifier(repeat=3600):
    return Notifier(["service"], group_wait=30, group_interval=300, repeat_interval=repeat)


def test_stage2_waits_and_sends_one_message():
    pager = notifier()
    pager.receive([alert("B")], 0)
    assert pager.tick(29) == []
    pager.receive([alert("B"), alert("A"), alert("P", "pending")], 29)
    assert pager.tick(30) == [
        {
            "group": {"service": "shop"},
            "firing": [
                {"alertname": "A", "service": "shop"},
                {"alertname": "B", "service": "shop"},
            ],
            "resolved": [],
        }
    ]
    assert pager.tick(31) == []


def test_stage2_a_new_alert_waits_for_the_interval():
    pager = notifier()
    pager.receive([alert("A")], 0)
    pager.tick(30)
    pager.receive([alert("B")], 40)
    assert pager.tick(329) == []
    assert names(pager.tick(330)) == [(["A", "B"], [])]
    assert pager.tick(630) == []


def test_stage2_the_interval_counts_from_every_look():
    pager = notifier()
    pager.receive([alert("A")], 0)
    pager.tick(30)
    assert pager.tick(330) == []
    pager.receive([alert("B")], 340)
    assert pager.tick(400) == []
    assert names(pager.tick(630)) == [(["A", "B"], [])]


def test_stage2_resolved_and_then_a_new_group():
    pager = notifier()
    pager.receive([alert("A"), alert("B")], 0)
    pager.tick(30)
    pager.receive([alert("A", "resolved")], 60)
    assert names(pager.tick(330)) == [(["B"], ["A"])]
    pager.receive([alert("B", "resolved")], 340)
    assert names(pager.tick(630)) == [([], ["B"])]
    pager.receive([alert("A")], 640)
    assert pager.tick(669) == []
    assert names(pager.tick(670)) == [(["A"], [])]


def test_stage2_what_came_and_went_is_not_mentioned():
    pager = notifier()
    pager.receive([alert("A")], 0)
    pager.receive([alert("A", "resolved")], 10)
    assert pager.tick(30) == []
    pager.receive([alert("A")], 40)
    assert pager.tick(69) == []
    assert names(pager.tick(70)) == [(["A"], [])]
    pager.receive([alert("A", "resolved")], 80)
    pager.receive([alert("A")], 90)
    assert pager.tick(370) == []


def test_stage2_repeats_while_it_lasts():
    pager = notifier(repeat=600)
    pager.receive([alert("A")], 0)
    sent = [now for now in range(0, 2000, 10) if pager.tick(now)]
    assert sent == [30, 630, 1230, 1830]


def test_stage2_groups_are_independent():
    pager = notifier()
    pager.receive([alert("A", service="web")], 0)
    pager.receive([alert("A", service="db")], 10)
    pager.receive([{"labels": {"alertname": "X"}, "state": "firing", "since": 0}], 10)
    assert [m["group"] for m in pager.tick(30)] == [{"service": "web"}]
    assert [m["group"] for m in pager.tick(40)] == [{"service": "db"}, {"service": ""}]


def test_stage2_an_unknown_resolved_alert_is_ignored():
    pager = notifier()
    pager.receive([alert("A", "resolved")], 0)
    assert pager.tick(1000) == []
