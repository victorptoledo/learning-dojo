from tot import parse_proposals, parse_score


def test_numbered_proposals():
    assert parse_proposals("1. 13 - 9 = 4\n2. 10 * 4 = 40", 3) == [
        "13 - 9 = 4",
        "10 * 4 = 40",
    ]


def test_verdicts():
    assert [
        parse_score(t) for t in ["sure", "likely", "impossible", "Score: 7/10"]
    ] == [1.0, 0.5, 0.0, 0.7]
