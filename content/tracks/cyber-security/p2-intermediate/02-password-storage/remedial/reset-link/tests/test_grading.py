import hashlib

import pytest

from reset import ResetLinks


class World:
    def __init__(self):
        self.now = 1_000.0
        self.rows = {}
        self.links = ResetLinks(self.rows, lambda: self.now)


@pytest.fixture
def world():
    return World()


def test_the_database_knows_only_a_digest(world):
    secret = world.links.create("ada")
    assert len(secret) >= 43
    assert secret not in repr(world.rows)
    digest = hashlib.sha256(secret.encode()).hexdigest()
    assert world.rows == {digest: {"user": "ada", "expires": 1_000 + 1_800}}
    assert world.links.redeem(digest) is None, "the digest from a stolen database opens nothing"


def test_secrets_are_different(world):
    assert len({world.links.create("ada") for _ in range(100)}) == 100


def test_the_time_ends(world):
    early, late = world.links.create("ada"), world.links.create("bob")
    world.now += 1_799
    assert world.links.redeem(early) == "ada"
    world.now += 1
    assert world.links.redeem(late) is None
    assert world.rows == {}


def test_a_new_link_ends_the_old_one(world):
    old, other = world.links.create("ada"), world.links.create("bob")
    new = world.links.create("ada")
    assert world.links.redeem(old) is None
    assert world.links.redeem(new) == "ada"
    assert world.links.redeem(other) == "bob"


def test_strange_secrets(world):
    world.links.create("ada")
    for secret in ("", "x", "ü" * 10, "a" * 1_000_000, "\ud800", "\0"):
        assert world.links.redeem(secret) is None
    assert len(world.rows) == 1


def test_the_page_tells_nothing(world):
    sent = []
    known = world.links.request("ada", {"ada"}, lambda user, secret: sent.append((user, secret)))
    unknown = world.links.request("eve", {"ada"}, lambda user, secret: sent.append((user, secret)))
    assert known == unknown == "If this address is known, we sent a link."
    ((user, secret),) = sent
    assert user == "ada" and world.links.redeem(secret) == "ada"
    assert world.rows == {}


def test_a_mail_that_was_not_sent(world):
    def broken(user, secret):
        raise ConnectionError("no mail server")

    assert world.links.request("ada", {"ada"}, broken) == "If this address is known, we sent a link."
    assert world.rows == {}


def test_cleaning_up(world):
    world.links.create("ada")
    world.now += 900
    late = world.links.create("bob")
    assert world.links.clean_up() == 0
    world.now += 900
    assert world.links.clean_up() == 1
    assert world.links.redeem(late) == "bob"
