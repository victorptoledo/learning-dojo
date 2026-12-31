from six import from_mac, parse, short


def test_many_ways_and_one_right_way():
    for text in ("2001:db8::1", "2001:DB8:0:0::1", "2001:0db8:0000:0000:0000:0000:0000:0001"):
        assert short(parse(text)) == "2001:db8::1"
    assert from_mac("2001:db8:0:5::/64", "52:54:00:12:34:56") == "2001:db8:0:5:5054:ff:fe12:3456"
