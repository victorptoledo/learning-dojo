# Network Security: Layers, Defences, Captures and Attack Frameworks

Applications run on networks, and many attacks begin there: discovering hosts, scanning ports,
sniffing traffic, sitting in the middle of a connection. This lesson gives a defender's view of
the network: the models and ports you need to read traffic, the controls that segment and watch
it, the tools to capture and scan it, the frameworks that name attacker behaviour, and the common
attack types.

## Models, protocols and ports

| OSI layer | TCP/IP | Examples | Attacks and controls |
| --- | --- | --- | --- |
| 7 Application | Application | HTTP, DNS, SMTP, SSH | injection, phishing; WAF, proxies |
| 6 Presentation, 5 Session | Application | TLS | downgrade, weak ciphers; TLS 1.3 |
| 4 Transport | Transport | TCP, UDP | SYN floods, port scans; firewalls |
| 3 Network | Internet | IPv4, IPv6, ICMP | spoofing, sweeps; ACLs, segmentation |
| 2 Data link | Link | Ethernet, Wi-Fi, ARP | ARP spoofing, rogue APs; port security, 802.1X |
| 1 Physical | Link | cables, radio | tapping, jamming; physical security |

A TCP connection opens with the **three-way handshake**: `SYN`, `SYN-ACK`, `ACK`. A closed port
answers `RST`; a filtered one does not answer. That is all a port scanner needs.

Ports worth knowing by heart: 20/21 FTP, 22 SSH, 23 Telnet, 25 SMTP, 53 DNS, 67/68 DHCP, 80 HTTP,
110 POP3, 123 NTP, 143 IMAP, 161 SNMP, 389 LDAP, 443 HTTPS, 445 SMB, 636 LDAPS, 1433 SQL Server,
3306 MySQL, 3389 RDP, 5432 PostgreSQL, 6379 Redis, 8080 alternative HTTP. Any of them open to the
internet unexpectedly is a finding.

Know your address space too: private ranges `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`;
loopback `127.0.0.0/8`; link-local `169.254.0.0/16` (where cloud metadata services live, a
classic SSRF target).

## Defences

- **Segmentation**: split the network into zones (internet-facing DMZ, application, data,
  management, user devices) with VLANs or cloud subnets, and allow only the flows each zone
  needs. **Zero trust** goes further: no implicit trust from network location, every request is
  authenticated and authorised (identity-aware proxies, mTLS, device posture).
- **Firewalls**: stateless packet filters and ACLs check each packet against ordered rules;
  **stateful** firewalls track connections so replies are allowed automatically; next-generation
  firewalls add application awareness. Policy is **default deny**: allow the known flows, log the
  rest. Cloud security groups are stateful firewalls per instance.
- **IDS and IPS**: an intrusion detection system watches traffic and alerts; a prevention system
  sits inline and blocks. Signature-based engines (Suricata, Snort) match known patterns;
  anomaly-based ones flag deviations. Zeek turns traffic into rich logs for hunting.
- **VPNs and tunnels**: IPsec and WireGuard for site-to-site and remote access; TLS-based VPNs.
  They encrypt in transit but extend the network to the device, which is why zero trust access
  is replacing many of them.
- **Wireless**: WPA3 (or WPA2-Enterprise with 802.1X), no WEP or WPS, separate guest networks,
  rogue access point detection.
- **Hardening the plumbing**: DNSSEC and DNS filtering, NTP for trustworthy timestamps, SNMPv3
  instead of v1/v2c, management interfaces on a separate network.

## Seeing the network: captures and scans

**Packet capture** records traffic for analysis:

```bash
sudo tcpdump -i eth0 -nn 'tcp port 443 and host 10.0.1.10' -w web.pcap   # capture to a file
tcpdump -nn -r web.pcap 'tcp[tcpflags] & tcp-syn != 0'                    # read it back, SYNs only
```

**Wireshark** opens the same pcap files with dissectors for hundreds of protocols; display
filters such as `tcp.flags.syn == 1 && tcp.flags.ack == 0` or `dns.qry.name contains "evil"` find
things fast. Captures contain secrets and personal data: store and share them like sensitive data.

**nmap** discovers hosts and services, and only ever against systems you are authorised to test:

```bash
nmap -sn 10.0.1.0/24                 # host discovery (ping sweep)
nmap -sS -p 1-1024 10.0.1.10         # SYN scan of the first 1024 ports
nmap -sV -sC 10.0.1.10               # service versions and default scripts
```

Defenders run the same scans to find what is exposed before attackers do, and recognise them
in logs: many SYNs to many ports from one source is a scan.

## Naming attacker behaviour

- The **Cyber Kill Chain** (Lockheed Martin) describes an intrusion as stages: reconnaissance,
  weaponisation, delivery, exploitation, installation, command and control, actions on
  objectives. Breaking any stage stops the attack.
- **MITRE ATT&CK** is a knowledge base of real-world **tactics** (the attacker's goal, such as
  Discovery or Credential Access) and **techniques** (how, with ids): T1046 Network Service
  Discovery (port scans), T1018 Remote System Discovery (ping sweeps), T1110 Brute Force, T1557
  Adversary-in-the-Middle, T1566 Phishing, T1071 Application Layer Protocol (C2 over HTTP or
  DNS). Detections, threat intelligence and red team reports use these ids so everyone speaks the
  same language. **D3FEND** maps the defensive side.
- The **Diamond Model** links adversary, capability, infrastructure and victim for each event.

## Common attack types

| Attack | What happens | Main defences |
| --- | --- | --- |
| **Social engineering** (phishing, spear phishing, vishing, pretexting, tailgating) | people are tricked into giving access | training, phishing-resistant MFA (passkeys), email authentication (SPF, DKIM, DMARC), reporting culture |
| **Man in the middle** (ARP spoofing, rogue Wi-Fi, DNS spoofing, SSL stripping) | traffic is intercepted or altered | TLS everywhere with HSTS, certificate validation, 802.1X, DNSSEC, dynamic ARP inspection |
| **Denial of service** (SYN flood, UDP amplification, application floods) | services are overwhelmed | CDN and scrubbing services, rate limits, SYN cookies, autoscaling |
| **Wireless attacks** (evil twin, deauthentication, WPA handshake cracking) | Wi-Fi access or traffic is captured | WPA3, strong passphrases or 802.1X, wireless IDS |
| **Reconnaissance and scanning** | targets and services are mapped | minimal exposure, segmentation, IDS alerts |
| **Password attacks** (brute force, credential stuffing, spraying) | accounts are guessed | MFA, lockouts and throttling, breached-password checks |
| **Malware and ransomware** | code runs, data is encrypted or stolen | EDR, patching, least privilege, offline backups |

## Summary

- Read traffic with the layer models, the TCP handshake and the common ports.
- Segment by zones with default-deny firewalls, watch with IDS, prefer zero trust access to flat
  VPN networks, and secure Wi-Fi and the network services themselves.
- Capture with tcpdump and Wireshark, scan your own networks with nmap, with authorisation.
- Describe attacks with the kill chain and ATT&CK ids, and know the main attack families and
  their defences.

## Further reading

- MITRE ATT&CK Enterprise matrix: <https://attack.mitre.org/matrices/enterprise/>
- Lockheed Martin, "The Cyber Kill Chain": <https://www.lockheedmartin.com/en-us/capabilities/cyber/cyber-kill-chain.html>
- NIST SP 800-207, "Zero Trust Architecture": <https://csrc.nist.gov/pubs/sp/800/207/final>
- NIST SP 800-41 Rev. 1, "Guidelines on Firewalls and Firewall Policy": <https://csrc.nist.gov/pubs/sp/800/41/r1/final>
- Nmap Reference Guide: <https://nmap.org/book/man.html>
- Wireshark User's Guide: <https://www.wireshark.org/docs/wsug_html_chunked/>
- tcpdump and libpcap: <https://www.tcpdump.org/>
