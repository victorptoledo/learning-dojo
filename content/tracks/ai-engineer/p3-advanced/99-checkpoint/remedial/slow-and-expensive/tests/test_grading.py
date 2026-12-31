import pytest
from trace_report import Span, critical_path, report, self_time, total_cost

SPANS = [
    Span("e", "c", "model", 5, 8, 0.20),
    Span("b", "a", "guard", 0, 4, 0.01),
    Span("a", None, "answer", 0, 10, 0.05),
    Span("d", "c", "search", 3, 5),
    Span("c", "a", "agent", 2, 9),
    Span("f", "c", "model", 5, 8, 0.10),
]


def test_costs_go_up_the_tree():
    assert total_cost(SPANS) == pytest.approx({"a": 0.36, "b": 0.01, "c": 0.30, "d": 0, "e": 0.20, "f": 0.10})


def test_time_without_children():
    assert self_time(SPANS) == pytest.approx({"a": 1, "b": 4, "c": 2, "d": 2, "e": 3, "f": 3})


def test_children_that_do_not_fit():
    spans = [Span("r", None, "r", 10, 20), Span("x", "r", "x", 8, 12), Span("y", "r", "y", 18, 30), Span("z", "r", "z", 11, 11.5), Span("w", "r", "w", 40, 50)]
    assert self_time(spans)["r"] == pytest.approx(6)
    assert self_time([Span("r", None, "r", 0, 1), Span("x", "r", "x", 0, 9)])["r"] == 0


def test_the_way_that_decided():
    assert critical_path(SPANS) == ["answer", "agent", "model"]
    spans = [Span("r", None, "r", 0, 9), Span("c", "r", "late start", 5, 8), Span("b", "r", "b", 1, 8), Span("a", "r", "a", 1, 8), Span("x", "a", "deep", 1, 2)]
    assert critical_path(spans) == ["r", "a", "deep"]
    assert critical_path([Span("r", None, "alone", 0, 9)]) == ["alone"]


def test_the_tree():
    assert report(SPANS) == "\n".join(
        ["answer 10.0s $0.36", "  guard 4.0s $0.01", "  agent 7.0s $0.30", "    search 2.0s $0.00", "    model 3.0s $0.20", "    model 3.0s $0.10"]
    )


def test_what_is_no_trace():
    root = Span("r", None, "r", 0, 1)
    for spans in ([], [root, Span("q", None, "q", 0, 1)], [root, Span("x", "nobody", "x", 0, 1)], [Span("x", "y", "x", 0, 1), Span("y", "x", "y", 0, 1)]):
        for function in (total_cost, self_time, critical_path, report):
            with pytest.raises(ValueError):
                function(spans)
