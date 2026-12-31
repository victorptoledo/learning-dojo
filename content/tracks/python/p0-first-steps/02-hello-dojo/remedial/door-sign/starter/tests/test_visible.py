from sign import door_sign


def test_a_free_room():
    assert door_sign("Library") == "Library: come in"
