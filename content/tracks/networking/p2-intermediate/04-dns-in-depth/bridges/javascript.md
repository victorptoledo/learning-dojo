---
from: javascript
status: draft
concept: "Turning names into addresses"
from_way: "dns.lookup and dns.resolve look alike and are not."
native_way: "A chain of caches with TTLs, from the authoritative server to your process."
sensei_tip: "dns.lookup uses getaddrinfo in a pool of four threads: many slow lookups also block file operations. dns.resolve goes to the network directly."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `dns.lookup(host)` | `getent hosts`: includes /etc/hosts |
| `dns.promises.resolveMx(name)` | `dig name MX` |
| `ENOTFOUND` | the name gave no address |
| `EAI_AGAIN` | the resolver did not answer: temporary |
