from bits import BitIndex, distance, to_bits


def test_signs():
    assert to_bits([0.5, -1.0, 2.0]) == 0b101
    assert distance(0b101, 0b001) == 1


def test_the_nearest_key():
    index = BitIndex(2)
    index.add("up", [0.1, 1.0])
    index.add("down", [0.1, -1.0])
    assert index.search([0.0, 2.0], k=1)[0][0] == "up"
