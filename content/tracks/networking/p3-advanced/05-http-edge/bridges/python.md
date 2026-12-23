---
from: python
status: draft
concept: "Living behind a proxy"
from_way: "request.remote_addr in Flask, with Gunicorn or Uvicorn behind a proxy."
native_way: "Several connections in a chain, each with its own timers and headers."
sensei_tip: "Werkzeug's ProxyFix(app, x_for=1) takes exactly the number of proxies you trust: set it to how many you really have."
---

| Python | On the network |
| --- | --- |
| `request.remote_addr` | the address of the last proxy |
| `uvicorn --timeout-keep-alive 75` | longer than the proxy's idle timer |
| `gunicorn --graceful-timeout` | draining |
| `HTTPS_PROXY` | a forward proxy, with `CONNECT` |
