---
from: javascript
status: draft
concept: "From a function call to packets"
from_way: "await fetch(url) resolves to a Response, and 'TypeError: fetch failed' hides everything below it."
native_way: "One call becomes a DNS lookup, a TCP and a TLS handshake and dozens of packets, each with four headers."
sensei_tip: "The Timing tab of the browser's network panel splits one request into DNS, connection, TLS, waiting and download: it is this lesson in five coloured bars."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `fetch(url)` | the application layer |
| `net.connect(port, host)` | transport and internet layers |
| `dns.lookup(host)` | names to addresses |
| `error.cause.code` | the real network error: `ENOTFOUND`, `ECONNREFUSED`, `ETIMEDOUT` |
