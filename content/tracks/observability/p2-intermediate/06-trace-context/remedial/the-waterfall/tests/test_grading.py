import pytest
from waterfall import Span, draw, own_time


def bars(*times, width=10):
    """The bars of spans without a parent."""
    spans = [Span(str(i), None, f"s{i}", *time) for i, time in enumerate(times)]
    return [line.split("  ")[1] for line in draw(spans, width).split("\n")]


def test_where_a_bar_begins_and_ends():
    assert bars((0, 100), (0, 10), (5, 11), (10, 20), (99, 100)) == ["██████████", "█·········", "██········", "·█········", "·········█"]


def test_very_short_ones():
    assert bars((0, 100), (0, 0), (50, 50), (100, 100)) == ["██████████", "█·········", "·····█····", "·········█"]
    assert bars((7, 7), (7, 7), width=3) == ["█··", "█··"]


def test_the_picture_begins_with_the_first_span():
    assert bars((1000, 1050), (1050, 1100)) == ["█████·····", "·····█████"]
    spans = [Span("1", None, "a", 10, 20), Span("2", "1", "b", 0, 40)]
    assert draw(spans, 4) == "a    ·█··  10 ms\n  b  ████  40 ms"


def test_the_order():
    spans = [Span("9", "1", "b", 5, 6), Span("8", "1", "a", 5, 6), Span("7", "1", "a", 5, 6, True), Span("6", "9", "x", 9, 10), Span("5", "1", "z", 2, 3), Span("1", None, "root", 0, 10)]
    lines = draw(spans, 2).split("\n")
    assert [line.split("  ")[0] or line.strip().split("  ")[0] for line in lines] == ["root", "z", "a", "a", "b", "x"]
    assert [line.endswith("!") for line in lines] == [False, False, True, False, False, False]
    assert lines[5].startswith("    x  ")


def test_a_lost_parent():
    spans = [Span("3", "gone", "late", 50, 100), Span("4", "3", "child", 60, 70), Span("1", None, "root", 0, 100)]
    assert draw(spans, 2) == "root     ██  100 ms\n? late   ·█   50 ms\n  child  ·█   10 ms"


def test_nothing():
    assert draw([]) == ""


@pytest.mark.parametrize(
    ("children", "expected"),
    [([], 100), ([(110, 130)], 80), ([(110, 130), (120, 150)], 60), ([(110, 190), (120, 130), (180, 200)], 10), ([(50, 110), (190, 999)], 80), ([(300, 400), (0, 50)], 100), ([(0, 999)], 0), ([(120, 120)], 100)],
)
def test_own_time(children, expected):
    spans = [Span("p", None, "p", 100, 200)] + [Span(str(i), "p", "c", *time) for i, time in enumerate(children)]
    assert own_time(spans, "p") == expected


def test_only_direct_children():
    spans = [Span("a", None, "a", 0, 100), Span("b", "a", "b", 0, 10), Span("c", "b", "c", 0, 90)]
    assert own_time(spans, "a") == 90
    with pytest.raises(KeyError):
        own_time(spans, "x")
