import pytest
from router import Refused, Router


class Place:
    def __init__(self, **config):
        self.now = 0.0
        self.router = Router(config, clock=lambda: self.now, check=self.check)

    def check(self, config):
        problems = [f"{key} is empty" for key, value in config.items() if not value]
        config.clear()
        return problems

    def change(self, minutes=None, **values):
        for key, value in values.items():
            self.router.set(key, value)
        return self.router.commit(",".join(values), minutes)


@pytest.fixture
def place():
    return Place(a="1", b="2")


def test_the_candidate_is_not_running(place):
    r = place.router
    r.set("c", "3")
    r.set("a", "9")
    r.delete("b")
    assert r.diff() == ["- a 1", "+ a 9", "- b 2", "+ c 3"]
    assert r.running == {"a": "1", "b": "2"}
    assert r.commit() == 1
    assert r.running == {"a": "9", "c": "3"}
    assert r.diff() == []
    with pytest.raises(KeyError):
        r.delete("b")


def test_nobody_changes_it_from_outside(place):
    place.router.running["a"] = "x"
    assert place.router.running["a"] == "1"
    start = {"a": "1"}
    router = Router(start, lambda: 0, lambda config: [])
    start["a"] = "x"
    assert router.running == {"a": "1"}


def test_problems(place):
    with pytest.raises(Refused) as error:
        place.change(c="", d="")
    assert error.value.problems == ["c is empty", "d is empty"]
    assert place.router.running == {"a": "1", "b": "2"}
    assert place.router.diff() == ["+ c ", "+ d "]
    assert len(place.router.history) == 1
    with pytest.raises(ValueError):
        Place(a="1").router.commit()


def test_confirmed_in_time(place):
    place.change(a="5", minutes=5)
    place.now = 299
    place.router.confirm()
    place.now = 9999
    assert place.router.running["a"] == "5"
    with pytest.raises(ValueError):
        place.router.confirm()


def test_too_late(place):
    place.change(a="5", minutes=5)
    place.router.set("z", "26")
    place.now = 300
    with pytest.raises(ValueError):
        place.router.confirm()
    assert place.router.running == {"a": "1", "b": "2"}
    assert place.router.diff() == []
    assert place.router.history == [(2, "not confirmed"), (1, "a"), (0, "start")]


@pytest.mark.parametrize("method", ["set", "delete", "diff", "commit", "rollback"])
def test_every_method_looks_at_the_clock(place, method):
    place.change(a="5", minutes=1)
    place.now = 60
    if method == "set":
        place.router.set("a", "5")
        assert place.router.diff() == ["- a 1", "+ a 5"]
    elif method == "delete":
        place.router.delete("a")
        assert place.router.diff() == ["- a 1"]
    elif method == "diff":
        assert place.router.diff() == []
    elif method == "commit":
        with pytest.raises(ValueError):
            place.router.commit()
    else:
        place.router.rollback()
        assert place.router.diff() == ["- a 1", "+ a 5"]


def test_another_commit_confirms(place):
    place.change(a="5", minutes=5)
    place.change(b="6")
    place.now = 9999
    assert place.router.running == {"a": "5", "b": "6"}


def test_two_that_wait(place):
    place.change(a="5", minutes=5)
    place.now = 200
    place.change(b="6", minutes=5)
    place.now = 400
    assert place.router.running == {"a": "5", "b": "6"}
    place.now = 500
    assert place.router.running == {"a": "1", "b": "2"}


def test_a_refused_commit_confirms_nothing(place):
    place.change(a="5", minutes=5)
    with pytest.raises(Refused):
        place.change(b="")
    place.now = 300
    assert place.router.running == {"a": "1", "b": "2"}


def test_going_back(place):
    place.change(a="2")
    place.change(a="3")
    place.router.rollback(2)
    assert place.router.running["a"] == "3"
    assert place.router.diff() == ["- a 3", "+ a 1"]
    assert place.router.commit("back") == 3
    place.router.rollback()
    assert place.router.diff() == ["- a 1", "+ a 3"]
    for back in (0, -1, 4):
        with pytest.raises(ValueError):
            place.router.rollback(back)
