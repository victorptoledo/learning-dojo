import pytest

from sessions import Refused, Sessions

DAY = 86_400


class World:
    def __init__(self):
        self.now = 1_000.0
        self.sessions = Sessions(lambda: self.now)

    def refused(self, token):
        with pytest.raises(Refused) as error:
            self.sessions.refresh(token)
        return str(error.value)


@pytest.fixture
def world():
    return World()


def test_unknown_tokens(world):
    world.sessions.login("ada")
    for token in ("", "x", "ü", "\ud800"):
        assert world.refused(token) == "unknown"
    world.sessions.logout("x")


def test_a_theft_ends_the_family(world):
    first = world.sessions.login("ada")
    phone = world.sessions.login("ada")
    second = world.sessions.refresh(first)
    world.now += 60
    assert world.refused(first) == "reused"
    assert world.refused(second) == "ended"
    assert world.refused(first) == "ended"
    assert world.sessions.active("ada") == 1
    assert world.sessions.refresh(phone)


def test_an_answer_that_was_lost(world):
    first = world.sessions.login("ada")
    second = world.sessions.refresh(first)
    world.now += 9
    assert world.sessions.refresh(first) == second
    assert world.sessions.refresh(first) == second
    world.now += 1
    assert world.refused(first) == "reused"


def test_no_second_chance_when_the_next_one_was_used(world):
    first = world.sessions.login("ada")
    second = world.sessions.refresh(first)
    third = world.sessions.refresh(second)
    assert world.refused(first) == "reused"
    assert world.refused(third) == "ended"


def test_tokens_get_old(world):
    token = world.sessions.login("ada")
    world.now += 14 * DAY - 1
    token = world.sessions.refresh(token)
    world.now += 14 * DAY
    assert world.refused(token) == "expired"
    assert world.sessions.active("ada") == 0


def test_a_family_gets_old(world):
    token = world.sessions.login("ada")
    for _ in range(8):
        world.now += 10 * DAY
        token = world.sessions.refresh(token)
    world.now += 10 * DAY - 1
    assert world.sessions.active("ada") == 1
    token = world.sessions.refresh(token)
    world.now += 1
    assert world.refused(token) == "expired"


def test_an_old_token_that_was_used_is_only_expired(world):
    first = world.sessions.login("ada")
    world.now += 10 * DAY
    second = world.sessions.refresh(first)
    world.now += 5 * DAY
    assert world.refused(first) == "expired"
    assert world.sessions.refresh(second)


def test_logout(world):
    first = world.sessions.login("ada")
    other = world.sessions.login("bob")
    second = world.sessions.refresh(first)
    world.sessions.logout(first)
    assert world.refused(second) == "ended"
    assert world.sessions.active("ada") == 0
    assert world.sessions.active("bob") == 1
    assert world.sessions.refresh(other)


def test_no_tokens_in_the_memory(world):
    first = world.sessions.login("ada")
    second = world.sessions.refresh(first)
    third = world.sessions.refresh(second)
    seen = repr(vars(world.sessions))
    assert first not in seen and second not in seen, "keep only the digest"
    assert len(third) >= 43
