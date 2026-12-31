import pytest
from mtr import Hop, diagnose, parse


def way(*hops):
    """(loss, best) for each hop. The names are h1, h2, …; None is a hop without an answer."""
    return [
        Hop(i, None, 100.0, 100, 0.0, 0.0) if hop is None else Hop(i, f"h{i}", float(hop[0]), 100, hop[1] + 1.0, float(hop[1]))
        for i, hop in enumerate(hops, start=1)
    ]


def found(*hops):
    return [(f.kind, f.hop, f.text) for f in diagnose(way(*hops))]


def test_reading():
    text = (
        "Start: 2031-05-01T10:00:00+0000\n"
        "HOST: laptop                      Loss%   Snt   Last   Avg  Best  Wrst StDev\n"
        "  1.|-- 192.168.0.1                0.0%    10    0.5   0.6   0.4   2.1   0.2\n"
        "  2.|-- ???                       100.0    10    0.0   0.0   0.0   0.0   0.0\n"
        " 13.|-- ae1.fra.example.net       12.5%    10  112.1 112.4 111.8 130.2   2.0\n"
    )
    assert parse(text) == [Hop(1, "192.168.0.1", 0.0, 10, 0.6, 0.4), Hop(2, None, 100.0, 10, 0.0, 0.0), Hop(13, "ae1.fra.example.net", 12.5, 10, 112.4, 111.8)]
    assert parse("nothing") == []


def test_all_is_well():
    assert found((0, 1), (0.5, 10), None, (1, 12)) == []
    assert diagnose([]) == []


def test_loss_that_stays():
    assert found((0, 1), (0, 5), (5, 10), (6, 11), (5, 12)) == [("loss", 3, "5.0% loss from 3 (h3)")]
    assert found((0, 1), (3, 10), None, (6, 11), (5, 12)) == [("loss", 2, "5.0% loss from 2 (h2)")]
    assert found((0, 1), (0, 10), (20, 12)) == [("loss", 3, "20.0% loss from 3 (h3)")]
    assert found((9, 1), (8, 10)) == [("loss", 1, "8.0% loss from 1 (h1)")]


def test_real_and_harmless_loss_together():
    assert found((0, 1), (70, 5), (0, 6), (10, 10), (40, 11), (10, 12)) == [
        ("loss", 4, "10.0% loss from 4 (h4)"),
        ("harmless", 2, "2 (h2) limits its answers"),
    ]
    assert found((0, 1), (2, 5), (10, 6)) == [("loss", 3, "10.0% loss from 3 (h3)"), ("harmless", 2, "2 (h2) limits its answers")]


def test_no_answer_at_the_end():
    assert found((0, 1), (30, 10), None, None) == [("unreachable", 2, "no answer after 2 (h2)"), ("harmless", 2, "2 (h2) limits its answers")]
    assert found(None, None) == [("unreachable", 0, "no answer from the start")]


@pytest.mark.parametrize(
    ("hops", "expected"),
    [
        ([(0, 1), (0, 5), (0, 90), (0, 91)], [("slow", 3, "85.0 ms between 2 (h2) and 3 (h3)")]),
        ([(0, 1), None, (0, 90)], [("slow", 3, "89.0 ms between 1 (h1) and 3 (h3)")]),
        ([(0, 600), (0, 610)], [("slow", 1, "600.0 ms between you and 1 (h1)")]),
        ([(0, 1), (0, 300), (0, 5)], []),
        ([(0, 1), (0, 300), (0, 80)], [("slow", 2, "79.0 ms between 1 (h1) and 2 (h2)")]),
        ([(0, 0), (0, 50)], []),
        ([(0, 0), (0, 60), (0, 120)], [("slow", 2, "60.0 ms between 1 (h1) and 2 (h2)")]),
    ],
)
def test_the_slow_link(hops, expected):
    assert found(*hops) == expected


def test_everything_at_once():
    assert [f[0] for f in found((5, 1), (0, 2), (10, 200), (10, 201))] == ["loss", "slow", "harmless"]
