# Packet Triage

The network security lesson went from the layers and ports of a network to firewalls, IDS
signatures, packet captures and the ATT&CK techniques attackers use to discover a network. In
this kata you write the core of a tiny analysis tool: a pcap decoder built on `struct`, a
first-match firewall with default deny, and detections for port scans, SSH brute force and ping
sweeps, each mapped to its ATT&CK technique. Press **Enter** to create the kata folder and open
it.
