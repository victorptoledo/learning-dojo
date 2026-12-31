from sessions import Sessions


def test_every_refresh_gives_a_new_token():
    sessions = Sessions(clock=lambda: 0)
    first = sessions.login("ada")
    second = sessions.refresh(first)
    third = sessions.refresh(second)
    assert len({first, second, third}) == 3
