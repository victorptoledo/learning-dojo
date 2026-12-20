---
from: python
status: draft
concept: "Network security"
from_way: "Running a dev server with host='0.0.0.0' and forgetting it."
native_way: "Expose only what is needed, and use Python to read captures and scan results when investigating."
sensei_tip: "scapy builds and dissects packets for authorised testing, and dpkt or pyshark read pcap files; for production capture, use tcpdump and analyse the file in Python."
---

| Python | Network security use |
| --- | --- |
| `socket` | understanding ports and handshakes |
| scapy | crafting packets in a lab |
| dpkt, pyshark | reading pcap files |
| python-nmap | driving authorised nmap scans |
| `ipaddress` | CIDR checks in firewall and allow-list code |
