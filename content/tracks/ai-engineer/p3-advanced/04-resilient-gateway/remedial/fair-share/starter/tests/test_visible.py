from share import Shares


def test_the_answer_was_shorter():
    shares = Shares({"search": 1000})
    ticket = shares.reserve("search", 100, 500)
    assert shares.left("search") == 400
    shares.settle(ticket, 50)
    assert shares.left("search") == 850
