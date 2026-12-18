---
from: javascript
status: draft
concept: "Running a Node.js service behind a proxy"
from_way: "node server.js on port 3000 with a .env file committed by mistake."
native_way: "The same process behind nginx or a load balancer, configured by environment variables validated at startup (zod, envalid)."
sensei_tip: "app.set('trust proxy', 'loopback, 10.0.0.0/8') makes req.ip and req.protocol use forwarded headers only from those proxies; 'true' trusts everyone."
---

| Express | Behind a proxy |
| --- | --- |
| `req.socket.remoteAddress` | `req.ip` with `trust proxy` |
| `.env` in the repository | variables injected by the platform |
| `process.on('SIGTERM')` | `server.close()` then exit |
