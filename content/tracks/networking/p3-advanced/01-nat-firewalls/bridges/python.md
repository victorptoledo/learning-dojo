---
from: python
status: draft
concept: "Things in the middle that change or drop packets"
from_way: "A SQLAlchemy pool with connections that 'suddenly' fail after a quiet night."
native_way: "A NAT or firewall on the path forgot the idle connection."
sensei_tip: "create_engine(..., pool_pre_ping=True, pool_recycle=300) hides the problem; keepalives avoid it."
---

| Python | On the network |
| --- | --- |
| `setsockopt(SOL_SOCKET, SO_KEEPALIVE, 1)` | keepalive, first probe after 2 hours by default |
| `setsockopt(IPPROTO_TCP, TCP_KEEPIDLE, 60)` | make it shorter than the timer |
| a `dict` with expiry times | the conntrack table |
| `request.remote_addr` | the NAT's address, not the user's |
