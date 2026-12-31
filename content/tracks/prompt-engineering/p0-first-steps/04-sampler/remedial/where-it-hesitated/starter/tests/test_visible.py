from math import log

from hesitation import Token, weak_spots


def test_the_amount_is_a_guess():
    tokens = [Token("Total: ", log(0.99)), Token("17", log(0.45), {"71": log(0.40), "11": log(0.1)}), Token(" euros", log(0.98))]
    [spot] = weak_spots(tokens)
    assert (spot.start, spot.end, spot.text, spot.instead) == (7, 9, "17", "71")
