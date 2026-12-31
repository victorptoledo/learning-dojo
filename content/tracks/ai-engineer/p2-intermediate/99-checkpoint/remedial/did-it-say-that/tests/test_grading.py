import pytest
from quotes import Quote, check, clean

SOURCES = {
    "meals": "Lunch is paid up to 20 euros\nin Germany.  In all other countries, it’s 30 euros (with a receipt).",
    "travel": "Take the train when you can. This paid ticket is yours.",
}


def verdicts(answer):
    return [quote.verdict for quote in check(answer, SOURCES)]


def test_all_verdicts():
    answer = '"take the train" [travel] “take the train” [meals] "take the plane" [travel] "take the train" [cars] "take the train", yes'
    assert check(answer, SOURCES) == [
        Quote("take the train", "travel", "ok"),
        Quote("take the train", "meals", "wrong source"),
        Quote("take the plane", "travel", "not found"),
        Quote("take the train", "cars", "unknown source"),
        Quote("take the train", None, "no source"),
    ]


@pytest.mark.parametrize(
    "quote",
    ["LUNCH is paid", "20  euros\n in germany", "in Germany. In all", "it's 30 euros", "it’s 30 euros", " up to 20 euros. ", "in all other countries,", "30 euros (with a receipt)"],
)
def test_the_same_text(quote):
    assert verdicts(f'"{quote}" [meals]') == ["ok"]


@pytest.mark.parametrize("quote", ["unch is paid", "is paid up t", "to 20 euro", "lunch is paid up to 30 euros", "lunch.is.paid is paid up"])
def test_not_the_same_text(quote):
    assert verdicts(f'"{quote}" [meals]') == ["not found"]


def test_whole_words_only():
    assert verdicts('"is paid ticket is" [travel]') == ["not found"]


def test_something_left_out():
    assert verdicts('"Lunch is paid ... in Germany" [meals]') == ["ok"]
    assert verdicts('"Lunch … 20 euros … 30 euros" [meals]') == ["ok"]
    assert verdicts('"lunch is paid ..." [meals] "... in all other countries" [meals]') == ["ok", "ok"]
    assert verdicts('"in Germany ... Lunch is paid" [meals]') == ["not found"]
    assert verdicts('"Lunch is paid ... paid up to" [meals]') == ["not found"]


def test_short_ones_are_names():
    assert check('The "meal" [meals] and the "big dinner" and "a ... b"', SOURCES) == []


def test_spaces_before_the_source():
    assert check('"take the train"\n  [travel]', SOURCES) == [Quote("take the train", "travel", "ok")]


def test_cleaning():
    answer = 'A “meal”: "Lunch is paid" [meals], "free wine for all" [meals]!\n"take the train" and “take the train” [x].'
    assert clean(answer, SOURCES) == 'A “meal”: "Lunch is paid" [meals], [quote removed]!\n[quote removed] and [quote removed].'
    assert clean("nothing\n here", SOURCES) == "nothing\n here"
