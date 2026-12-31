from moving import human, network_seconds


def test_ten_gigabytes_over_one_gigabit():
    assert network_seconds(10 * 10**9, 10**9) == 100
    assert human(100) == "1.7 minutes"
