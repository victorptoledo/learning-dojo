from waterfall import Span, draw, own_time

SPANS = [
    Span("4", "3", "bank", 45, 175, error=True),
    Span("1", None, "checkout", 0, 200),
    Span("3", "1", "pay", 30, 180, error=True),
    Span("2", "1", "stock", 0, 20),
]


def test_a_checkout():
    assert draw(SPANS).split("\n") == [
        "checkout  ████████████████████  200 ms",
        "  stock   ██··················   20 ms",
        "  pay     ···███████████████··  150 ms !",
        "    bank  ····██████████████··  130 ms !",
    ]
    assert own_time(SPANS, "1") == 30
