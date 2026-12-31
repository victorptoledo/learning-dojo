from reset import ResetLinks


def test_a_link_works_once():
    links = ResetLinks({}, clock=lambda: 0)
    secret = links.create("ada")
    assert links.redeem(secret) == "ada"
    assert links.redeem(secret) is None
