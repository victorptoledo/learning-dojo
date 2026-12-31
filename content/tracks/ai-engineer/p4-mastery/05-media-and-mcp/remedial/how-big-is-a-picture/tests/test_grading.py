import pytest
from pictures import fit, price, strips, tokens


def test_tiles():
    assert tokens(1, 1) == 1
    assert tokens(28, 28) == 1
    assert tokens(29, 28) == 2
    assert tokens(1000, 1000) == 36 * 36


def test_small_pictures_stay():
    for size in [(1, 1), (1092, 1092), (1568, 784), (100, 1568)]:
        assert fit(*size) == size


def test_the_edge_or_the_tokens_decide():
    assert fit(3136, 100) == (1568, 50)
    width, height = fit(4000, 3000)
    assert (width, height) == (1270, 952)
    assert tokens(width, height) <= 1568
    assert fit(3000, 4000) == (952, 1270)
    assert fit(2000, 2000) == (1092, 1092)


def test_a_very_thin_line():
    assert fit(100_000, 1) == (1568, 1)
    assert fit(1, 100_000) == (1, 1568)


def test_a_long_page():
    assert strips(1000, 3000) == [(0, 0, 1000, 1204), (0, 1148, 1000, 2352), (0, 2296, 1000, 3000)]
    assert strips(1000, 1204) == [(0, 0, 1000, 1204)]
    assert strips(1000, 1205) == [(0, 0, 1000, 1204), (0, 1148, 1000, 1205)]
    assert strips(1568, 1000) == [(0, 0, 1568, 784), (0, 728, 1568, 1000)]


def test_a_narrow_page_and_another_overlap():
    assert strips(300, 3000, overlap=0) == [(0, 0, 300, 1568), (0, 1568, 300, 3000)]


def test_every_piece_fits():
    for width in (27, 500, 1000, 1400, 1568):
        for left, top, right, bottom in strips(width, 9999):
            assert fit(right - left, bottom - top) == (right - left, bottom - top)


def test_wrong_sizes():
    for size in [(0, 5), (5, 0), (-1, 5)]:
        for function in (tokens, fit, strips):
            with pytest.raises(ValueError):
                function(*size)
    with pytest.raises(ValueError):
        strips(1569, 10)


def test_the_price():
    assert price([(28, 28), (2000, 2000)], 3.0) == pytest.approx((1 + 1521) * 3 / 1e6)
    assert price([], 3.0) == 0
