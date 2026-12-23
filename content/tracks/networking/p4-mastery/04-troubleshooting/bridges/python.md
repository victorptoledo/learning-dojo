---
from: python
status: draft
concept: "Finding out where the time goes"
from_way: "py-spy, logging and a traceback that ends in recv."
native_way: "The same idea outside the process: split the time by layer and look at the packets."
sensei_tip: "response.elapsed measures until the headers arrive, not the download: do not use it to blame the bandwidth."
---

| Python | On the network |
| --- | --- |
| `py-spy dump` stuck in `recv` | waiting for the network or the other side |
| `time.perf_counter()` around each step | `curl -w` |
| `git bisect` | dividing the path in half |
| `scapy.rdpcap("case.pcap")` | reading a capture in code |
