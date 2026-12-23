from sampler import errors, fraction


def test_half_way():
    assert fraction("0" * 19 + "8" + "0" * 12) == 0.5


def test_an_error_is_always_wanted():
    assert errors()([{"status": "OK"}, {"status": "ERROR"}]) == 1
