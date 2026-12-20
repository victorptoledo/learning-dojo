---
from: go
status: draft
concept: "Network security"
from_way: "http.ListenAndServe(\":8080\", nil) on every interface with no timeouts."
native_way: "Bind deliberately, set server timeouts against slow clients, and use Go's networking libraries for capture and scanning tools."
sensei_tip: "gopacket decodes pcap files and live captures layer by layer; many scanners and network tools (such as naabu and parts of the Nmap-like ecosystem) are written in Go."
---

| Go | Network security use |
| --- | --- |
| `net.Listen("tcp", "127.0.0.1:8080")` | bind only where needed |
| `http.Server{ReadHeaderTimeout: ...}` | resist slowloris-style DoS |
| gopacket | decode captures |
| `crypto/tls` with defaults | no `InsecureSkipVerify` |
