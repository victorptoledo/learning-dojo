from tunnel import Link, Result, diagnose, inner_mtu, mss, send


def test_a_vpn():
    inside = inner_mtu(1500, ["ipv4", "udp", "wireguard"])
    assert inside == 1440
    assert mss(inside) == 1400
    path = [Link("office", 1500), Link("vpn", 1440, icmp=False)]
    assert send(path, 100) == Result("delivered", pieces=1)
    assert send(path, 1500) == Result("lost", at="vpn")
    assert diagnose(path, 1460) == "large pages hang: set the mss to 1400"
