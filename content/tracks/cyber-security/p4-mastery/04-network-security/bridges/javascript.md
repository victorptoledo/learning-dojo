---
from: javascript
status: draft
concept: "Network security"
from_way: "A Node server listening on every interface, with the database port open in docker-compose."
native_way: "Publish only the ports clients need, keep internal services on internal networks, and use TLS everywhere."
sensei_tip: "In Docker Compose, ports: publishes to the host (and often the internet); services on the same network reach each other without it, so most databases should have no ports: entry at all."
---

| Node.js habit | Network view |
| --- | --- |
| `app.listen(3000)` | binds every interface; put a proxy in front |
| `ports: ["5432:5432"]` in compose | an exposed database |
| `NODE_TLS_REJECT_UNAUTHORIZED=0` | invites man in the middle |
| `net` module | raw TCP for learning handshakes |
