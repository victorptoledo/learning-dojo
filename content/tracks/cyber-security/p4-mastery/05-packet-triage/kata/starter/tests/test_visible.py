from pcapgen import pcap, tcp

from netsec import Firewall, Packet, parse_pcap


def test_one_syn_packet():
    assert parse_pcap(pcap([tcp("198.51.100.7", "10.0.1.10", 51000, 443, "S")])) == [
        Packet(1_700_000_000.25, "198.51.100.7", "10.0.1.10", "tcp", 51000, 443, "S"),
    ]


def test_default_deny():
    assert Firewall([]).decide(Packet(0.0, "198.51.100.7", "10.0.1.10", "tcp", 1, 22, "S")) == "deny"
