from trips import Distance


def test_adds_two_distances():
    assert Distance(800) + Distance(450) == Distance(1250)
