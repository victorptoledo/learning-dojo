from query import build_query


def test_one_value_becomes_a_placeholder():
    assert build_query("SELECT * FROM users WHERE id = {user_id}", user_id=7) == (
        "SELECT * FROM users WHERE id = ?",
        (7,),
    )
