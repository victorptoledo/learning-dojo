from pictures import fit, tokens


def test_a_small_icon_and_a_photo():
    assert tokens(56, 57) == 6
    assert fit(56, 57) == (56, 57)
    assert fit(4000, 1000) == (1568, 392)
