from quotes import Quote, check

SOURCES = {"meals": "Lunch is paid up to 20 euros.", "travel": "Take the train when you can."}


def test_a_good_quote_and_an_invented_one():
    answer = 'We pay: "Lunch is paid up to 20 euros" [meals]. Also "dinner is always free" [meals].'
    assert check(answer, SOURCES) == [
        Quote("Lunch is paid up to 20 euros", "meals", "ok"),
        Quote("dinner is always free", "meals", "not found"),
    ]
