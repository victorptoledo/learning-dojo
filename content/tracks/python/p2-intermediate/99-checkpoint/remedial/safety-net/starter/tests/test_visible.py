from safety import fallback


def test_the_fallback_value_replaces_the_error():
    @fallback(0)
    def to_int(text):
        return int(text)

    assert to_int("7") == 7
    assert to_int("seven") == 0
