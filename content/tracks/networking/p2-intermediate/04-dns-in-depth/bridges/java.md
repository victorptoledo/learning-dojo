---
from: java
status: draft
concept: "Turning names into addresses"
from_way: "InetAddress.getByName(host) and a cache inside the JVM that you did not ask for."
native_way: "A chain of caches with TTLs, from the authoritative server to your process."
sensei_tip: "The JVM ignores the record's TTL: it caches for 30 seconds by default, and forever in some old configurations. Set networkaddress.cache.ttl."
---

| Java | On the network |
| --- | --- |
| `UnknownHostException` | NXDOMAIN, no answer or SERVFAIL: ask `dig` which |
| `networkaddress.cache.ttl` | a TTL of the JVM's own |
| `networkaddress.cache.negative.ttl` | how long 'not found' lasts |
| JNDI `DirContext` with `dns:` | `MX`, `TXT` and `SRV` records |
