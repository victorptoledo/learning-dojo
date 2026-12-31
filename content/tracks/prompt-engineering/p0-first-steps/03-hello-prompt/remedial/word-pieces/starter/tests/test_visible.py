from pieces import cut, learn


def test_low_and_lower():
    pairs = learn("low low lower", merges=2)
    assert pairs == [("l", "o"), ("lo", "w")]
    assert cut("slow", pairs) == ["s", "low"]
