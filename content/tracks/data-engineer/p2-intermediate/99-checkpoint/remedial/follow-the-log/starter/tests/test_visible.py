from replica import Change, Replica


def test_a_row_lives_and_dies():
    replica = Replica()
    replica.apply([Change("c", "users", 1, {"name": "Ada"}, 10), Change("u", "users", 1, {"name": "Ada L."}, 11)])
    assert replica.rows("users") == {1: {"name": "Ada L."}}
    replica.apply([Change("d", "users", 1, None, 12)])
    assert replica.rows("users") == {}
    assert replica.position == 12
