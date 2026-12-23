---
from: java
status: draft
concept: "Things in the middle that change or drop packets"
from_way: "A pool such as HikariCP with connections that 'suddenly' fail after a quiet night."
native_way: "A NAT or firewall on the path forgot the idle connection."
sensei_tip: "Set HikariCP's keepaliveTime and a maxLifetime shorter than the shortest idle timer on the path."
---

| Java | On the network |
| --- | --- |
| `socket.setKeepAlive(true)` | keepalive, first probe after 2 hours by default |
| `ExtendedSocketOptions.TCP_KEEPIDLE` | make it shorter than the timer |
| a `HashMap` with expiry | the conntrack table |
| Spring Security's `anyRequest().denyAll()` | default deny |
