import pytest
from share import Shares, TryLater


class Clock:
    time = 1000.0

    def __call__(self):
        return self.time


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def shares(clock):
    return Shares({"a": 1000, "b": 300}, now=clock)


def wait(shares, *request):
    with pytest.raises(TryLater) as error:
        shares.reserve(*request)
    return error.value.seconds


def test_teams_do_not_disturb_each_other(shares):
    shares.reserve("a", 500, 500)
    assert shares.left("a") == 0
    assert shares.left("b") == 300
    shares.reserve("b", 300, 0)
    assert wait(shares, "a", 1, 0) == pytest.approx(60)


def test_what_never_fits(shares):
    with pytest.raises(ValueError):
        shares.reserve("b", 1, 300)
    with pytest.raises(KeyError):
        shares.reserve("c", 1, 1)
    assert shares.left("b") == 300


def test_the_window_slides(shares, clock):
    shares.reserve("a", 600, 0)
    clock.time += 30
    shares.reserve("a", 300, 0)
    assert shares.left("a") == 100
    clock.time += 29
    assert shares.left("a") == 100
    clock.time += 1
    assert shares.left("a") == 700
    clock.time += 30
    assert shares.left("a") == 1000


def test_how_long_to_wait(shares, clock):
    for tokens in (500, 300, 200):
        shares.reserve("a", tokens, 0)
        clock.time += 10
    assert wait(shares, "a", 0, 500) == pytest.approx(30)
    assert wait(shares, "a", 0, 501) == pytest.approx(40)
    assert wait(shares, "a", 0, 1000) == pytest.approx(50)
    clock.time += 30
    shares.reserve("a", 500, 0)


def test_a_refused_request_costs_nothing(shares, clock):
    shares.reserve("a", 900, 0)
    wait(shares, "a", 200, 0)
    assert shares.left("a") == 100


def test_settling_keeps_the_time(shares, clock):
    ticket = shares.reserve("a", 100, 900)
    clock.time += 50
    shares.settle(ticket, 400)
    assert shares.left("a") == 500
    assert wait(shares, "a", 501, 0) == pytest.approx(10)
    clock.time += 10
    assert shares.left("a") == 1000


def test_canceled_and_late(shares, clock):
    ticket = shares.reserve("a", 100, 900)
    shares.cancel(ticket)
    assert shares.left("a") == 1000
    with pytest.raises(ValueError):
        shares.settle(ticket, 5)
    late = shares.reserve("a", 100, 900)
    clock.time += 70
    shares.settle(late, 900)
    assert shares.left("a") == 1000
    with pytest.raises(ValueError):
        shares.settle(late, 900)
    with pytest.raises(ValueError):
        shares.cancel(late)


def test_two_equal_tickets_are_two(shares):
    first = shares.reserve("a", 100, 100)
    second = shares.reserve("a", 100, 100)
    shares.settle(first, 0)
    shares.settle(second, 50)
    assert shares.left("a") == 750
