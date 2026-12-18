---
from: python
status: draft
concept: "Architecture styles"
from_way: "A Django project with everything in views, whatever the problem."
native_way: "Plug-ins through entry points, pipelines with generators, MVT on the server and event-driven workers where they fit."
sensei_tip: "Package entry points (importlib.metadata.entry_points) are how pytest, Flask extensions and many CLIs load plugins: a microkernel built into Python packaging."
---

| Style | Python example |
| --- | --- |
| microkernel | entry points, pytest plugins (pluggy) |
| pipeline | generator chains, Airflow tasks |
| MVC | Django's MVT (model, view, template) |
| event-driven | Celery workers, Kafka consumers |
| reactive | asyncio streams, RxPY |
