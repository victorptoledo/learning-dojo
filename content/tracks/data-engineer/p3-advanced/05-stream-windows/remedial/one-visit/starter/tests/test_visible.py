from sessions import Session, Sessions


def test_a_coffee_break():
    sessions = Sessions(gap=30, lateness=0)
    assert sessions.add("ada", 100) == "new"
    assert sessions.add("ada", 120) == "extended"
    assert sessions.add("ada", 150) == "new"
    assert sessions.closed() == [Session("ada", 100, 120, 2)]
    assert sessions.open_sessions("ada") == [Session("ada", 150, 150, 1)]
