---
from: javascript
status: draft
concept: "Proxies, mesh, logs and artifacts"
from_way: "Express listening on a public port, console.log, npm install on the server."
native_way: "A reverse proxy in front, pino JSON logs to stdout, images from a registry promoted by digest."
sensei_tip: "app.set('trust proxy', ['10.0.0.5', '10.0.0.6']) makes req.ip honour X-Forwarded-For only from those proxies; 'trust proxy', true trusts anyone and is spoofable."
---

| Node.js habit | Platform equivalent |
| --- | --- |
| Express on port 443 | TLS at the proxy |
| `console.log` strings | pino JSON lines collected by a shipper |
| `npm install` in production | a built image from a registry |
| retry wrappers in fetch | mesh policy or one well-placed retry |
