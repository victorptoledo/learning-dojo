---
from: go
status: draft
concept: "From a function call to packets"
from_way: "http.Get(url) returns a response, and a *url.Error wraps everything below it."
native_way: "One call becomes a DNS lookup, a TCP and a TLS handshake and dozens of packets, each with four headers."
sensei_tip: "net/http/httptrace gives you a callback for DNS, connect, TLS and first byte: print the times once and you will never forget the order."
---

| Go | On the network |
| --- | --- |
| `http.Get(url)` | the application layer |
| `net.Dial("tcp", addr)` | transport and internet layers |
| `net.LookupHost(host)` | names to addresses |
| `errors.As(err, &opErr)` | `net.OpError` says which operation failed: dial, read or write |
