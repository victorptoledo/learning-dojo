import pytest
from pcapgen import arp, icmp, pcap, tcp, udp

from netsec import Finding, Firewall, Packet, detect, parse_pcap

ATTACKER = "203.0.113.66"
WEB = "10.0.1.10"


# ---- parse_pcap --------------------------------------------------------------------------

def test_tcp_udp_and_icmp_packets_are_decoded():
    data = pcap([tcp("198.51.100.7", WEB, 51000, 443, "S"), udp("10.0.1.5", "10.0.0.2", 5353, 53), icmp(ATTACKER, WEB)])
    assert parse_pcap(data) == [
        Packet(1_700_000_000.25, "198.51.100.7", WEB, "tcp", 51000, 443, "S"),
        Packet(1_700_000_001.25, "10.0.1.5", "10.0.0.2", "udp", 5353, 53),
        Packet(1_700_000_002.25, ATTACKER, WEB, "icmp", icmp_type=8),
    ]


def test_tcp_flags_are_written_in_the_order_s_a_f_r_p_u():
    flags = [p.flags for p in parse_pcap(pcap([tcp("1.1.1.1", WEB, 1, 80, f) for f in ["SA", "A", "FA", "R", "PA", "AS"]]))]
    assert flags == ["SA", "A", "AF", "R", "AP", "SA"]


def test_big_endian_files_and_non_ipv4_frames():
    data = pcap([arp(), tcp("1.1.1.1", WEB, 1, 22), arp()], big_endian=True)
    assert [(p.src, p.dport) for p in parse_pcap(data)] == [("1.1.1.1", 22)]


@pytest.mark.parametrize("data", [b"", b"\x00" * 24, pcap([tcp("1.1.1.1", WEB, 1, 22)])[:-5]])
def test_bad_or_truncated_files_raise_value_error(data):
    with pytest.raises(ValueError):
        parse_pcap(data)


# ---- Firewall ----------------------------------------------------------------------------

RULES = [
    "# management network may SSH anywhere",
    "allow tcp from 10.0.9.0/24 to any port 22",
    "deny tcp from any to any port 22",
    "allow tcp from any to 10.0.1.10 port 443",
    "allow tcp from any to 10.0.1.0/24 port 8000-8100   # app ports",
    "allow udp from 10.0.0.0/8 to 10.0.0.2 port 53",
    "deny icmp from 203.0.113.0/24 to any",
    "allow icmp from any to any",
    "",
]


def pkt(proto, src, dst, dport=None, **extra):
    return Packet(0.0, src, dst, proto, 40000 if dport else None, dport, **extra)


def test_first_matching_rule_wins():
    fw = Firewall(RULES)
    assert fw.decide(pkt("tcp", "10.0.9.4", WEB, 22)) == "allow"
    assert fw.decide(pkt("tcp", "10.0.8.4", WEB, 22)) == "deny"
    assert fw.decide(pkt("tcp", ATTACKER, WEB, 443)) == "allow"
    assert fw.decide(pkt("udp", "10.7.0.1", "10.0.0.2", 53)) == "allow"
    assert fw.decide(pkt("icmp", ATTACKER, WEB, icmp_type=8)) == "deny"
    assert fw.decide(pkt("icmp", "198.51.100.1", WEB, icmp_type=8)) == "allow"


def test_port_ranges_and_networks():
    fw = Firewall(RULES)
    assert fw.decide(pkt("tcp", ATTACKER, "10.0.1.77", 8000)) == "allow"
    assert fw.decide(pkt("tcp", ATTACKER, "10.0.1.77", 8100)) == "allow"
    assert fw.decide(pkt("tcp", ATTACKER, "10.0.1.77", 8101)) == "deny"
    assert fw.decide(pkt("tcp", ATTACKER, "10.0.2.77", 8000)) == "deny"
    assert fw.decide(pkt("udp", ATTACKER, "10.0.0.2", 53)) == "deny"


def test_anything_unmatched_is_denied():
    assert Firewall([]).decide(pkt("tcp", ATTACKER, WEB, 443)) == "deny"
    assert Firewall(["allow any from any to any"]).decide(pkt("udp", ATTACKER, WEB, 9)) == "allow"


@pytest.mark.parametrize("rule", [
    "permit tcp from any to any",
    "allow tcp any to any",
    "allow tcp from any to any port",
    "allow icmp from any to any port 7",
    "allow tcp from 10.0.0.0/33 to any",
    "allow tcp from any to any port 9-1",
    "allow tcp from any to any port 70000",
    "allow sctp from any to any",
])
def test_bad_rules_raise_value_error(rule):
    with pytest.raises(ValueError):
        Firewall([rule])


# ---- detect ------------------------------------------------------------------------------

def test_a_syn_scan_is_found_and_normal_traffic_is_not():
    frames = [tcp(ATTACKER, WEB, 60000, port, "S") for port in range(20, 32)]
    frames += [tcp("198.51.100.7", WEB, 50000 + i, 443, "S") for i in range(30)]
    frames += [tcp("198.51.100.8", WEB, 50000, port, "SA") for port in range(20, 40)]
    findings = detect(parse_pcap(pcap(frames)))
    assert findings == [Finding("port-scan", ATTACKER, WEB, "T1046", 12)]


def test_the_threshold_counts_distinct_ports_per_target():
    frames = [tcp(ATTACKER, WEB, 60000, 80, "S") for _ in range(20)]
    frames += [tcp(ATTACKER, f"10.0.2.{n}", 60000, 80 + n, "S") for n in range(20)]
    frames += [tcp(ATTACKER, WEB, 60000, port, "S") for port in range(100, 104)]
    assert detect(parse_pcap(pcap(frames)), threshold=5) == [Finding("port-scan", ATTACKER, WEB, "T1046", 5)]


def test_ssh_brute_force_and_ping_sweep_with_attack_ids_in_order():
    frames = [tcp("198.51.100.9", WEB, 40000 + i, 22, "S") for i in range(6)]
    frames += [icmp(ATTACKER, f"10.0.1.{n}") for n in range(1, 13)]
    frames += [icmp(f"10.0.1.{n}", ATTACKER, kind=0) for n in range(1, 13)]
    frames += [tcp("198.51.100.10", WEB, 40000 + i, 22, "S") for i in range(4)]
    assert detect(parse_pcap(pcap(frames))) == [
        Finding("ping-sweep", ATTACKER, None, "T1018", 12),
        Finding("ssh-brute-force", "198.51.100.9", WEB, "T1110", 6),
    ]
