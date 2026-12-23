# Troubleshooting: From Symptom to Evidence

Anyone can restart things until it works. The professional answer has three parts: what is wrong, how
you know, and whose it is. This lesson gives you the method, the tools and the signatures.

## Before any command

"The network is slow" is not a problem yet. Ask:

- **What exactly?** One page, one file copy, everything? An error, or a delay? How many seconds?
- **Who, and who not?** One user, one office, one zone? The *difference* between those who suffer and those who do not is your best clue.
- **Since when, and what changed?** Deployments, certificates, routes, firewall rules. Most outages follow a change.
- **All the time, or sometimes?** At certain hours means load; one in four means a hash or one bad server.

## Divide the path

Do not test everything: **cut in half**. If curl from the server itself is fast, the application is healthy and the problem is between. If it is slow from the next machine too, look there. Then test one layer at
a time, from below or from the middle:

| Question | Tool | Good sign |
| --- | --- | --- |
| Do I have an address, a route, a neighbour? | `ip addr`, `ip route get X`, `ip neigh` | the gateway is `REACHABLE` |
| Does the name resolve, and to what? | `getent hosts`, `dig` | the same everywhere |
| Is the port open? | `nc -vz host 443` | at once. Refused or timeout? |
| Is TLS right? | `openssl s_client` | chain and name correct |
| Does the application answer? | `curl -v` | the expected status |
| Is there loss or delay on the way? | `mtr -rwc 100 host` | under 0.1% loss at the **last** hop |
| How fast is the path itself? | `iperf3` | near what you pay for |
| What does the kernel see? | `ss -ti`, `nstat`, `ip -s link` | few retransmissions, no errors |

One line answers "which part is slow":

```bash
curl -so /dev/null -w 'dns %{time_namelookup} tcp %{time_connect} tls %{time_appconnect} first %{time_starttransfer} total %{time_total}\n' https://api.example.com/
dns 0.004 tcp 0.025 tls 0.048 first 2.310 total 2.330
```

The numbers accumulate. Here everything is quick until TLS, and then there are 2.26 seconds of waiting: it is the application.

## Capturing

When opinions differ, look at the packets:

```bash
tcpdump -ni eth0 -w case.pcap 'host 203.0.113.9 and port 443'     # save, open in Wireshark
tcpdump -nr case.pcap 'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'    # only the openings and the resets
```

- Filter by host and port, and use `-n`. Limit the time or the size (`-c`, `-W`, `-C`).
- Capture **at both ends at the same time**. Sent here and not received there: the path lost it. Received and not answered: the host.
- A capture contains data and perhaps secrets. `-s 128` keeps only the headers, and you must treat the file as confidential.
- With offloading, a capture on the sending host shows "packets" of 64 KB: the network card cuts them later. It is not an error.

## The signatures

| You see | It is |
| --- | --- |
| SYN, SYN, SYN, with no answer | dropped: firewall, route, dead host |
| SYN, then RST | nobody listens on the port |
| handshake fine, then the same **large** segment again and again | MTU black hole |
| three duplicate ACKs, then a retransmission, now and then | normal loss; count the percentage |
| `win 0` from the receiver | the receiving program does not read |
| request, quick ACK, seconds of silence, answer | a slow application |
| RST after some minutes of silence | an idle timer in the middle, or at the other end |
| answers in time, one after another, hundreds of times | too many round trips: the program is chatty |

The most useful is the sixth. The ACK is sent by the server's **kernel**, so its delay is the network's; the delay until the data is the program's.

## Traps

- **Ping is not the service.** It may be blocked, or have priority, or go through another path.
- **Loss at a middle hop** of `mtr` that does not continue to the end is only that router not answering.
- **Average latency lies.** Look at the 99th percentile; loss shows up there, as steps of 200 ms and more.
- **Physical errors exist.** `ip -s link` with growing errors is a cable, an optic or a duplex mismatch.
- **Change one thing at a time**, and write down what you did, or you will not know what fixed it.

## Telling others

> From 14:02 to 14:07, 100 of 100 connections from 10.10.0.7 to 203.0.113.9:443 completed the handshake in 21 ms. The first byte took 2.3 s
> (p50). Capture attached: the ACK of the request arrives after 20 ms. The time is spent in the server.

Time, addresses, numbers, evidence, conclusion. A provider or another team can act on that; on "it is slow", they cannot.

## Summary

- Define the problem and find who does not have it before touching anything.
- Divide the path, and test one layer at a time with the right tool.
- `curl -w` splits the time; `ss -ti` and `mtr` find loss; captures at both ends settle discussions.
- A quick ACK with a late answer is the application, not the network.

## Further reading

- Brendan Gregg, "The USE Method": <https://www.brendangregg.com/usemethod.html>
- `tcpdump(1)`: <https://www.tcpdump.org/manpages/tcpdump.1.html> and `pcap-filter(7)`: <https://www.tcpdump.org/manpages/pcap-filter.7.html>
- Wireshark User's Guide, "TCP Analysis": <https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html>
- Julia Evans, "How I use Wireshark": <https://jvns.ca/blog/2018/06/19/what-i-use-wireshark-for/>
- Everything curl, "Write out": <https://everything.curl.dev/usingcurl/verbose/writeout.html>
