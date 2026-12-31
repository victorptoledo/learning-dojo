from gates import add, xor


def test_two_gates_and_a_sum():
    assert [xor(0, 0), xor(0, 1), xor(1, 0), xor(1, 1)] == [0, 1, 1, 0]
    assert add([1, 1, 0], [1, 0, 0]) == ([0, 0, 1], 0)
