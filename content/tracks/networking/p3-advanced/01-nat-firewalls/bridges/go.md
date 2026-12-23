---
from: go
status: draft
concept: "Things in the middle that change or drop packets"
from_way: "A database/sql pool that returns 'connection reset by peer' after a quiet period."
native_way: "A NAT or firewall on the path forgot the idle connection."
sensei_tip: "Go enables TCP keepalive every 15 seconds on dialled connections, so this problem is rare until you use a custom Dialer."
---

| Go | On the network |
| --- | --- |
| `net.Dialer{KeepAlive: 30 * time.Second}` | keepalives |
| `db.SetConnMaxIdleTime(5 * time.Minute)` | close before the firewall forgets |
| a `map` with expiry times | the conntrack table |
| `r.RemoteAddr` | the NAT's or proxy's address |
