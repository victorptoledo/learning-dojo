import asyncio
import time

import pytest
from trips import Distance, shared_stops, shortest


class FakePlanner:
    def __init__(self, answer, seconds=0.0):
        self.answer = answer
        self.seconds = seconds

    async def distance(self, route):
        await asyncio.sleep(self.seconds)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer


def test_sum_works():
    assert sum([Distance(1), Distance(2), Distance(3)]) == Distance(6)


def test_distances_compare_and_sort():
    assert Distance(1) < Distance(2)
    assert Distance(2) >= Distance(2)
    assert max(Distance(5), Distance(9), Distance(7)) == Distance(9)


def test_unsupported_operands_end_in_a_type_error():
    for operation in (
        lambda: Distance(1) + 5,
        lambda: 5 + Distance(1),
        lambda: Distance(1) < 5,
        lambda: Distance(1) + 0,
    ):
        with pytest.raises(TypeError):
            operation()


def test_the_operators_return_not_implemented_so_the_other_side_can_answer():
    assert Distance(1).__add__(5) is NotImplemented
    assert Distance(1).__lt__(5) is NotImplemented


def test_distances_stay_hashable_values():
    assert len({Distance(1), Distance(1), Distance(2)}) == 2


def test_the_text_of_a_distance():
    assert str(Distance(850)) == "850 m"
    assert str(Distance(999)) == "999 m"
    assert str(Distance(1000)) == "1.0 km"
    assert f"{Distance(12_345)}" == "12.3 km"


def test_the_shortest_answer_wins_and_failures_are_ignored():
    planners = [
        FakePlanner(Distance(900)),
        FakePlanner(ConnectionError()),
        FakePlanner(Distance(700)),
    ]
    assert asyncio.run(shortest("home-work", planners)) == Distance(700)


def test_the_planners_are_asked_at_the_same_time():
    planners = [FakePlanner(Distance(n), 0.2) for n in range(1, 11)]
    start = time.perf_counter()
    asyncio.run(shortest("home-work", planners))
    assert time.perf_counter() - start < 1.0


@pytest.mark.parametrize("planners", [[], [FakePlanner(ConnectionError())]])
def test_no_answer_at_all(planners):
    with pytest.raises(LookupError):
        asyncio.run(shortest("home-work", planners))


def test_shared_stops_keep_the_order_of_the_first_list():
    assert shared_stops(["d", "a", "c", "a"], ["a", "b", "d"]) == ["d", "a"]
    assert shared_stops(["a"], []) == []


def test_shared_stops_are_fast_on_long_lists():
    first = [f"stop {n}" for n in range(40_000)]
    second = [f"stop {n}" for n in range(20_000, 60_000)]
    start = time.perf_counter()
    assert len(shared_stops(first, second)) == 20_000
    assert time.perf_counter() - start < 1.0
