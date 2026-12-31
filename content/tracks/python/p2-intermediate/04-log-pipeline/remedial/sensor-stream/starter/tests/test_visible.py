from stream import readings


def test_reads_numbers_and_skips_the_rest():
    assert list(readings(["20.5\n", "error", "", "21"])) == [20.5, 21.0]
