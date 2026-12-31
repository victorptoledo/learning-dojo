from votes import clean


def test_cleans_the_votes():
    assert clean([" Ada", "", "GRACE "]) == ["ada", "grace"]
