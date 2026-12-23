from investigate import onset, suspects


def test_three_bad_minutes_in_a_row():
    points = [{"minute": m, "good": good, "total": 100} for m, good in enumerate([100, 90, 90, 90])]
    assert onset(points, 0.999) == 1


def test_the_closest_change_comes_first():
    changes = [{"minute": 5, "what": "deploy"}, {"minute": 9, "what": "flag"}]
    assert [change["what"] for change in suspects(changes, 10)] == ["flag", "deploy"]
