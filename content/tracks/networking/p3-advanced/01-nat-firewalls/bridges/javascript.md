---
from: javascript
status: draft
concept: "Things in the middle that change or drop packets"
from_way: "An http.Agent or a pg pool with ECONNRESET on the first request after a quiet period."
native_way: "A NAT, firewall or balancer on the path forgot the idle connection."
sensei_tip: "Give the pool an idle timeout shorter than the one of the box in the middle: you should be the one that closes."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `socket.setKeepAlive(true, 60_000)` | keepalives every minute |
| `idleTimeoutMillis` in `pg.Pool` | close before the firewall forgets |
| a `Map` with expiry times | the conntrack table |
| CORS | not a firewall: it only guides browsers |
