from addresses import format_ipv4, kind, parse_ipv4


def test_an_address_is_a_number():
    assert parse_ipv4("192.168.0.10") == 3232235530


def test_and_back():
    assert format_ipv4(3232235530) == "192.168.0.10"


def test_kinds():
    assert kind("10.1.2.3") == "private"
    assert kind("8.8.8.8") == "public"
