import pytest
from cache import Block, best_order, price, shared_tokens

A = Block("a", 600)
B = Block("b", 500)
C = Block("c", 3000)


def test_only_the_beginning_counts():
    assert shared_tokens([A, B, C], [A, B, C]) == 4100
    assert shared_tokens([A, B, C], [A, B]) == 1100
    assert shared_tokens([A, B, C], [Block("x", 1), B, C]) == 0
    assert shared_tokens([A, B, C], [A, B, Block("x", 1), C]) == 1100
    assert shared_tokens([], [C]) == 0


def test_too_small_for_the_cache():
    assert shared_tokens([A, C], [A, B]) == 0
    assert shared_tokens([Block("m", 1000)], [Block("m", 1000)]) == 1000


def test_the_price_of_a_chat():
    assert price([[C]], 4.0) == pytest.approx(3000 * 1.25 * 4 / 1e6)
    assert price([[C], [C, B]], 1.0) == pytest.approx((3750 + 300 + 625) / 1e6)
    assert price([[B], [B]], 1.0) == pytest.approx(1000 / 1e6)
    assert price([], 1.0) == 0


def test_any_earlier_request_can_help():
    other = [Block("z", 2000)]
    assert price([[C, A], other, [C, A, B]], 1.0) == pytest.approx((4500 + 2500 + 360 + 625) / 1e6)


def test_the_stable_things_first():
    date, rules, question, tools = Block("date", 5, 0.5), Block("rules", 9), Block("?", 3, 1.0), Block("tools", 9)
    blocks = [date, rules, question, tools]
    assert best_order(blocks) == [rules, tools, date, question]
    assert blocks == [date, rules, question, tools]
