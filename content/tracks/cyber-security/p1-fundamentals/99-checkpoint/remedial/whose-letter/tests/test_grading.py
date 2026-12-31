import pytest

from mailroom import Forbidden, Letter, MailRoom, NotFound, NotLoggedIn, User

ADA = User("ada", "resident")
BOB = User("bob", "resident")
CLERK = User("kim", "clerk")
STRANGE = User("ada", "admin")


@pytest.fixture
def room():
    return MailRoom([Letter(7, "ada", "for ada"), Letter(3, "bob", "for bob"), Letter(5, "ada", "old", opened=True)])


def test_reading(room):
    assert room.read(ADA, 7) == "for ada"
    assert room.letters[7].opened
    with pytest.raises(Forbidden):
        room.read(CLERK, 3)
    assert not room.letters[3].opened


def test_strangers_learn_nothing(room):
    messages = set()
    for letter_id in (3, 99):
        for action in (room.read, room.throw_away, lambda user, i: room.forward(user, i, "eve")):
            with pytest.raises(NotFound) as error:
                action(ADA, letter_id)
            messages.add(str(error.value))
    assert messages == {"no such letter"}
    assert room.letters[3] == Letter(3, "bob", "for bob")


def test_lists(room):
    assert room.list(ADA) == [5, 7]
    assert room.list(BOB) == [3]
    assert room.list(CLERK) == [3, 5, 7]
    assert room.list(User("eve", "resident")) == []


def test_only_a_clerk_delivers(room):
    new_id = room.deliver(CLERK, "bob", "news")
    assert new_id not in (3, 5, 7)
    assert room.read(BOB, new_id) == "news"
    for user in (ADA, STRANGE):
        with pytest.raises(Forbidden):
            room.deliver(user, "ada", "x")
    assert MailRoom([]).deliver(CLERK, "bob", "x") == 1


def test_forwarding(room):
    room.forward(ADA, 7, "bob")
    assert room.read(BOB, 7) == "for ada"
    with pytest.raises(NotFound):
        room.read(ADA, 7)
    room.forward(CLERK, 3, "ada")
    assert room.letters[3].owner == "ada"
    for user in (ADA, CLERK):
        with pytest.raises(Forbidden):
            room.forward(user, 5, "bob")


def test_throwing_away(room):
    with pytest.raises(Forbidden):
        room.throw_away(CLERK, 7)
    room.throw_away(ADA, 7)
    assert room.list(CLERK) == [3, 5]
    with pytest.raises(NotFound):
        room.throw_away(CLERK, 7)


def test_an_unknown_role_has_no_rights(room):
    assert room.list(STRANGE) == []
    with pytest.raises(NotFound):
        room.read(STRANGE, 7)
    with pytest.raises(NotFound):
        room.throw_away(STRANGE, 7)


def test_nobody_is_logged_in(room):
    for action in (
        lambda: room.read(None, 99),
        lambda: room.list(None),
        lambda: room.deliver(None, "ada", "x"),
        lambda: room.forward(None, 99, "x"),
        lambda: room.throw_away(None, 99),
    ):
        with pytest.raises(NotLoggedIn):
            action()


def test_a_clerk_can_have_letters_too():
    room = MailRoom([Letter(1, "kim", "for kim")])
    assert room.read(CLERK, 1) == "for kim"
    room.throw_away(CLERK, 1)
    assert room.letters == {}
