import pytest

from mailroom import Letter, MailRoom, NotFound, User


def test_only_my_letters():
    room = MailRoom([Letter(41, "ada", "hello"), Letter(42, "bob", "secret")])
    ada = User("ada", "resident")
    assert room.read(ada, 41) == "hello"
    with pytest.raises(NotFound):
        room.read(ada, 42)
