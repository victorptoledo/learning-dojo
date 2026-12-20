---
from: python
status: draft
concept: "Running a Python service behind a proxy"
from_way: "flask run or manage.py runserver, with settings in a settings.py per environment."
native_way: "Gunicorn or Uvicorn behind nginx, settings from the environment with pydantic-settings."
sensei_tip: "Werkzeug's ProxyFix(x_for=1, x_proto=1) or Uvicorn's --forwarded-allow-ips trust a fixed number or set of proxies; never trust all of them on a public port."
---

| Development | Production |
| --- | --- |
| `flask run` | `gunicorn -w 4 app:app` |
| `settings_dev.py` | `pydantic_settings.BaseSettings` |
| `request.remote_addr` | after `ProxyFix` |
