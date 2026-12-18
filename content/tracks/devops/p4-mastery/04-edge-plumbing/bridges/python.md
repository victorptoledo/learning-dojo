---
from: python
status: draft
concept: "Proxies, mesh, logs and artifacts"
from_way: "Gunicorn exposed directly, print and logging to files, wheels built on the server."
native_way: "Gunicorn or Uvicorn behind a reverse proxy, structured logs to stdout, images built once in CI."
sensei_tip: "Behind a proxy, Werkzeug's ProxyFix(x_for=1) or Uvicorn's --forwarded-allow-ips set the client address from X-Forwarded-For, but only for the proxies you list."
---

| Python habit | Platform equivalent |
| --- | --- |
| `gunicorn -b 0.0.0.0:443` | proxy terminates TLS, app listens on a private port |
| `logging` to files | JSON logs (structlog) to stdout |
| `pip install` on the server | an image or wheel from a registry |
| requests retries in code | mesh retries with budgets |
