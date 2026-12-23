---
from: javascript
status: draft
concept: "Code that meets an IPv6 address"
from_way: "fetch hides the family, and Node.js has raced both by default since version 20."
native_way: "One host has several addresses with different scopes, and DNS returns both families."
sensei_tip: "'localhost' may resolve to ::1 first: a server that listens only on 127.0.0.1 then refuses the connection from Node.js."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `dns.lookup(host, { all: true })` | both families |
| `autoSelectFamily` | Happy Eyeballs |
| `server.listen(port)` | listens on `::`, both families |
| `req.socket.remoteAddress` | `::ffff:10.0.0.5` is IPv4 inside IPv6 |
