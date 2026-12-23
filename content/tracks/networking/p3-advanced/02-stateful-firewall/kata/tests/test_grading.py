import pytest

from conntrack import Firewall, Packet, Verdict

LAPTOP, SITE, DNS = "10.0.0.5", "203.0.113.9", "10.0.0.2"
NEW, OLD, RELATED = Verdict("accept", "new"), Verdict("accept", "established"), Verdict("accept", "related")
REFUSED, INVALID = Verdict("drop", "new"), Verdict("drop", "invalid")


def out(flags="A", sport=50000, proto="tcp", dport=443):
    return Packet(proto, LAPTOP, sport, SITE, dport, flags if proto == "tcp" else "")


def back(flags="A", sport=50000, proto="tcp", dport=443):
    return Packet(proto, SITE, dport, LAPTOP, sport, flags if proto == "tcp" else "")


def firewall(**options):
    return Firewall(lambda packet: packet.src.startswith("10."), **options)


def open_connection(fw, now=0.0, sport=50000):
    assert fw.handle(out("S", sport), now) == NEW
    assert fw.handle(back("SA", sport), now) == OLD
    assert fw.handle(out("A", sport), now) == OLD


def test_a_whole_connection():
    fw = firewall()
    open_connection(fw)
    assert fw.handle(back("A"), 5) == OLD
    assert fw.entries(5) == 1


def test_every_part_of_the_identity_counts():
    fw = firewall()
    open_connection(fw)
    assert fw.handle(back("A", sport=50001), 1) == INVALID
    assert fw.handle(back("A", dport=80), 1) == INVALID
    assert fw.handle(Packet("tcp", "203.0.113.10", 443, LAPTOP, 50000, "A"), 1) == INVALID
    assert fw.handle(back(proto="udp"), 1) == REFUSED


@pytest.mark.parametrize("flags", ["SA", "A", "F", "FA", "R", "RA", ""])
def test_only_a_pure_syn_starts_tcp(flags):
    fw = firewall()
    assert fw.handle(out(flags), 0) == INVALID
    assert fw.entries(0) == 0


def test_a_refused_packet_leaves_nothing_behind():
    fw = firewall()
    assert fw.handle(back("S"), 0) == REFUSED
    assert fw.entries(0) == 0
    assert fw.handle(out("SA"), 1) == INVALID


def test_a_repeated_syn_belongs_to_the_same_conversation():
    fw = firewall()
    fw.handle(out("S"), 0)
    assert fw.handle(out("S"), 1) == OLD
    assert fw.entries(1) == 1


def test_a_syn_without_an_answer_is_forgotten():
    fw = firewall()
    fw.handle(out("S"), 0)
    assert fw.entries(119.9) == 1
    assert fw.entries(120) == 0
    assert fw.handle(back("SA"), 120) == INVALID


def test_an_idle_connection_lasts_two_hours_from_the_last_packet():
    fw = firewall()
    open_connection(fw)
    assert fw.handle(back("A"), 7000) == OLD
    assert fw.handle(out("A"), 14_199) == OLD
    assert fw.handle(back("A"), 14_199 + 7200) == INVALID


def test_a_reset_ends_it_at_once():
    fw = firewall()
    open_connection(fw)
    assert fw.handle(back("RA"), 1) == OLD
    assert fw.entries(1) == 0
    assert fw.handle(back("A"), 1) == INVALID


def test_both_fins_shorten_the_memory():
    fw = firewall()
    open_connection(fw)
    fw.handle(out("FA"), 10)
    assert fw.handle(back("A"), 500) == OLD, "half closed: the other side may still send"
    fw.handle(back("FA"), 600)
    assert fw.handle(out("A"), 601) == OLD
    assert fw.entries(720) == 1
    assert fw.entries(721) == 0


def test_two_fins_from_the_same_side_are_a_retransmission():
    fw = firewall()
    open_connection(fw)
    fw.handle(out("FA"), 10)
    fw.handle(out("FA"), 11)
    assert fw.entries(500) == 1


def test_a_port_reused_after_closing_is_a_new_conversation():
    fw = firewall()
    open_connection(fw)
    fw.handle(out("FA"), 10)
    fw.handle(back("FA"), 10)
    assert fw.handle(out("S"), 20) == NEW
    assert fw.handle(back("SA"), 20) == OLD
    assert fw.entries(1000) == 1, "the new connection has the long timer"


def test_the_policy_is_asked_again_for_a_reused_port():
    allowed = [True]
    fw = Firewall(lambda packet: allowed[0])
    open_connection(fw)
    fw.handle(out("FA"), 10)
    fw.handle(back("FA"), 10)
    allowed[0] = False
    assert fw.handle(out("S"), 20) == REFUSED


def test_udp_waits_less_until_someone_answers():
    fw = firewall()
    assert fw.handle(out(proto="udp"), 0) == NEW
    assert fw.handle(out(proto="udp"), 29) == OLD
    assert fw.entries(58) == 1
    assert fw.handle(back(proto="udp"), 58) == OLD
    assert fw.entries(177) == 1
    assert fw.handle(back(proto="udp"), 178) == REFUSED, "too late: now it is a stranger"


def test_ping():
    fw = firewall()
    ping, pong = Packet("icmp", LAPTOP, 0, SITE, 0), Packet("icmp", SITE, 0, LAPTOP, 0)
    assert fw.handle(pong, 0) == REFUSED
    assert fw.handle(ping, 0) == NEW
    assert fw.handle(pong, 1) == OLD
    assert fw.entries(31) == 0


def test_icmp_errors_about_a_conversation_are_related():
    fw = firewall()
    open_connection(fw)
    router = "198.51.100.1"
    too_big = Packet("icmp", router, 0, LAPTOP, 0, about=out("A"))
    assert fw.handle(too_big, 1) == RELATED
    assert fw.handle(Packet("icmp", router, 0, SITE, 0, about=back("A")), 1) == RELATED
    assert fw.handle(Packet("icmp", router, 0, LAPTOP, 0, about=out("A", sport=1)), 1) == INVALID
    assert fw.entries(1) == 1, "an error does not create an entry"


def test_an_icmp_error_does_not_keep_a_conversation_alive():
    fw = firewall()
    fw.handle(out("S"), 0)
    fw.handle(Packet("icmp", "198.51.100.1", 0, LAPTOP, 0, about=out("S")), 100)
    assert fw.entries(120) == 0


def test_a_full_table_refuses_newcomers_only():
    fw = firewall(max_entries=2)
    open_connection(fw, sport=1)
    open_connection(fw, sport=2)
    assert fw.handle(out("S", sport=3), 1) == REFUSED
    assert fw.handle(back("A", sport=1), 1) == OLD
    fw.handle(out("R", sport=2), 2)
    assert fw.handle(out("S", sport=3), 2) == NEW


def test_expired_entries_make_room():
    fw = firewall(max_entries=1)
    fw.handle(out("S", sport=1), 0)
    assert fw.handle(out("S", sport=2), 120) == NEW
