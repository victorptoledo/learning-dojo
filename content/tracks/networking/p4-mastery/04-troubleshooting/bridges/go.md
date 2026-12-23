---
from: go
status: draft
concept: "Finding out where the time goes"
from_way: "pprof, and a goroutine dump full of 'IO wait'."
native_way: "The same idea outside the process: split the time by layer and look at the packets."
sensei_tip: "net/http/httptrace gives you DNS, connect, TLS and first byte from inside your own program: log them for slow requests only."
---

| Go | On the network |
| --- | --- |
| goroutines in `IO wait` | waiting for the network or the other side |
| `httptrace.ClientTrace` | `curl -w` |
| `GODEBUG=http2debug=1` | `curl -v` for HTTP/2 |
| `gopacket` | reading a capture in code |
