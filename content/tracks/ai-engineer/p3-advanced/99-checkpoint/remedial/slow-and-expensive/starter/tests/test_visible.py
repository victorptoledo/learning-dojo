from trace_report import Span, report

SPANS = [
    Span("3", "1", "model", 2.5, 9.0, 0.4),
    Span("1", None, "answer", 0.0, 9.0),
    Span("2", "1", "search", 0.0, 2.0),
]


def test_the_model_was_slow():
    assert report(SPANS) == "answer 9.0s $0.40\n  search 2.0s $0.00\n  model 6.5s $0.40"
