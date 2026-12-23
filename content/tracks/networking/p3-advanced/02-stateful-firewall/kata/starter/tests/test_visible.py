from conntrack import Firewall, Packet, Verdict

LAPTOP, SITE = "10.0.0.5", "203.0.113.9"


def from_inside(packet):
    return packet.src.startswith("10.")


def test_a_reply_gets_in_without_a_rule():
    firewall = Firewall(from_inside)
    assert firewall.handle(Packet("tcp", LAPTOP, 50000, SITE, 443, "S"), 0) == Verdict("accept", "new")
    assert firewall.handle(Packet("tcp", SITE, 443, LAPTOP, 50000, "SA"), 0.1) == Verdict("accept", "established")


def test_a_stranger_does_not():
    assert Firewall(from_inside).handle(Packet("tcp", SITE, 443, LAPTOP, 50000, "S"), 0) == Verdict("drop", "new")


def test_an_ack_out_of_nowhere_is_invalid():
    assert Firewall(from_inside).handle(Packet("tcp", LAPTOP, 50000, SITE, 443, "A"), 0) == Verdict("drop", "invalid")
