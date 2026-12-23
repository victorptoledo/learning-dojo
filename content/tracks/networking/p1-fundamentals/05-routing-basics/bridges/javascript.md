---
from: javascript
status: draft
concept: "Choosing the next hop"
from_way: "Your code connects to an address and never sees a route; ENETUNREACH is all it says."
native_way: "The kernel looks up the longest prefix in its table for each packet."
sensei_tip: "Express picks the first route that matches; a router picks the most specific, whatever the order. Do not carry the first idea into the second."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| Express: the first match wins | firewall rules, not routing |
| `ENETUNREACH` | no route in the local table |
| `EHOSTUNREACH` | nobody answered on the last link |
| a redirect limit in `fetch` | the TTL: a limit against loops |
