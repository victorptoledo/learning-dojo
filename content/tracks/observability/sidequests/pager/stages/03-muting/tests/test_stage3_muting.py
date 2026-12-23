import pytest
from pager import Notifier, matches, muted_by

DOWN = {"alertname": "DatabaseDown", "service": "db", "severity": "critical", "site": "eu"}
SLOW = {"alertname": "Slow", "service": "shop", "severity": "warning", "site": "eu"}
RULE = {"source": ['severity="critical"'], "target": ['severity="warning"'], "equal": ["site"]}


def fire(pager, *alerts, now=0, state="firing"):
    pager.receive([{"labels": labels, "state": state, "since": now} for labels in alerts], now)


def heard(messages):
    return [tuple([x["alertname"] for x in m[part]] for part in ("firing", "resolved")) for m in messages]


@pytest.mark.parametrize(
    ("matcher", "expected"),
    [
        ('service="shop"', True),
        ('service!="shop"', False),
        ('service=~"sh.*|db"', True),
        ('service=~"sho"', False),
        ('service!~"sho"', True),
        ('team=""', True),
        ('team!="core"', True),
        ('team=~".+"', False),
    ],
)
def test_stage3_matchers(matcher, expected):
    assert matches([matcher], SLOW) is expected
    assert matches([matcher, 'site="us"'], SLOW) is False


@pytest.mark.parametrize("bad", ["service", "service=shop", '="shop"', 'service=="shop"'])
def test_stage3_bad_matchers(bad):
    with pytest.raises(ValueError):
        matches([bad], SLOW)


def test_stage3_silence_only_during_its_time():
    silence = {"id": 7, "matchers": ['alertname="Slow"'], "starts": 100, "ends": 200}
    answers = [muted_by(SLOW, [], [silence], [], now) for now in (99, 100, 199, 200)]
    assert answers == [None, "silence 7", "silence 7", None]
    assert muted_by(DOWN, [], [silence], [], 150) is None


def test_stage3_inhibition():
    assert muted_by(SLOW, [SLOW, DOWN], [], [RULE], 0) == "inhibited by DatabaseDown"
    assert muted_by(DOWN, [SLOW, DOWN], [], [RULE], 0) is None
    assert muted_by(SLOW, [SLOW, {**DOWN, "site": "us"}], [], [RULE], 0) is None
    assert muted_by(SLOW, [SLOW], [], [RULE], 0) is None


def test_stage3_alerts_cannot_mute_each_other():
    both = {"source": ['site="eu"'], "target": ['site="eu"'], "equal": ["site"]}
    assert muted_by(SLOW, [SLOW, DOWN], [], [both], 0) is None


def test_stage3_a_silence_needs_a_reason_and_an_end():
    pager = Notifier([], 0, 60, 600, max_silence=1000)
    match = ['service="shop"']
    for arguments in [
        (match, 0, 10, "", "why"),
        (match, 0, 10, "ana", "  "),
        (match, 10, 10, "ana", "why"),
        (match, 0, 1001, "ana", "why"),
        ([], 0, 10, "ana", "why"),
        (['service=~".*"'], 0, 10, "ana", "why"),
        (['service!="db"'], 0, 10, "ana", "why"),
    ]:
        with pytest.raises(ValueError):
            pager.silence(*arguments)
    assert pager.silence(match, 0, 1000, "ana", "migration") == 1
    assert pager.silence(match, 0, 10, "ana", "again") == 2


def test_stage3_silenced_alerts_are_heard_when_it_ends():
    pager = Notifier([], 0, 60, 6000)
    pager.silence(['alertname="Slow"'], 0, 100, "ana", "migration")
    fire(pager, SLOW)
    assert pager.tick(0) == []
    assert pager.tick(60) == []
    assert heard(pager.tick(120)) == [(["Slow"], [])]


def test_stage3_a_silence_is_not_a_resolution_nor_a_reason_to_repeat():
    pager = Notifier([], 0, 60, 120)
    fire(pager, SLOW)
    assert heard(pager.tick(0)) == [(["Slow"], [])]
    pager.silence(['alertname="Slow"'], 10, 1000, "ana", "known")
    assert [pager.tick(now) for now in range(60, 400, 60)] == [[]] * 6
    fire(pager, SLOW, now=400, state="resolved")
    assert heard(pager.tick(420)) == [([], ["Slow"])]


def test_stage3_what_people_know_is_not_repeated_after_a_silence():
    pager = Notifier([], 0, 60, 6000)
    fire(pager, SLOW)
    pager.tick(0)
    pager.silence(['alertname="Slow"'], 10, 100, "ana", "known")
    fire(pager, DOWN, now=20)
    assert heard(pager.tick(60)) == [(["DatabaseDown"], [])]
    assert pager.tick(120) == []


def test_stage3_a_cause_in_another_group_mutes():
    pager = Notifier(["service"], 0, 60, 6000, inhibitions=[RULE])
    pager.silence(['alertname="DatabaseDown"'], 0, 1000, "ana", "on it")
    fire(pager, SLOW, DOWN)
    assert pager.tick(0) == []
    fire(pager, DOWN, now=30, state="resolved")
    assert heard(pager.tick(60)) == [(["Slow"], [])]
