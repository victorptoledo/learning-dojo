import pytest
from luck import compare, flaky, needed


def versions(better, worse, both=5, none=5):
    pairs = [(False, True)] * better + [(True, False)] * worse + [(True, True)] * both + [(False, False)] * none
    return {str(i): a for i, (a, _) in enumerate(pairs)}, {str(i): b for i, (_, b) in enumerate(pairs)}


@pytest.mark.parametrize(
    ("better", "worse", "chance", "verdict"),
    [
        (0, 0, 1, "cannot say"),
        (1, 0, 1, "cannot say"),
        (5, 0, 0.0625, "cannot say"),
        (6, 0, 0.03125, "better"),
        (0, 6, 0.03125, "worse"),
        (5, 5, 1, "cannot say"),
        (5, 4, 1, "cannot say"),
        (7, 2, 0.1796875, "cannot say"),
        (9, 1, 0.021484375, "better"),
        (2, 12, 0.012939453125, "worse"),
    ],
)
def test_the_coin(better, worse, chance, verdict):
    result = compare(*versions(better, worse))
    assert result.chance == pytest.approx(chance)
    assert result.verdict == verdict
    assert (len(result.better), len(result.worse)) == (better, worse)


def test_equal_cases_say_nothing():
    assert compare(*versions(6, 0, both=1000)).chance == compare(*versions(6, 0, both=0)).chance


def test_many_cases():
    result = compare(*versions(1500, 1300))
    assert result.verdict == "better"
    assert 0.0001 < result.chance < 0.001


def test_different_cases():
    with pytest.raises(ValueError):
        compare({"a": True}, {"b": True})
    with pytest.raises(ValueError):
        compare({"a": True}, {"a": True, "b": True})


def test_how_much_more():
    assert needed(6, 0) == 1
    assert needed(7, 2) == 2
    assert needed(2, 7) == 2
    assert needed(1, 0) == 6
    assert needed(6, 0, limit=0.01) == 2
    m = needed(11, 10)
    assert m > 50
    with pytest.raises(ValueError):
        needed(3, 3)
    with pytest.raises(ValueError):
        needed(0, 0)


def test_cases_that_are_a_coin_toss():
    runs = [{"sure": True, "never": False, "z": i < 5, "b": i < 3, "a": i < 7, "c": i < 9} for i in range(10)]
    assert list(flaky(runs).items()) == [("z", 0.5), ("a", 0.7), ("b", 0.3), ("c", 0.9)]
    thirds = [{"y": i < 1, "x": i < 2} for i in range(3)]
    assert list(flaky(thirds)) == ["x", "y"]
    assert flaky([{"a": True}]) == {}
    assert flaky([]) == {}
