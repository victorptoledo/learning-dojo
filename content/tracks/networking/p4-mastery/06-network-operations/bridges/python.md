---
from: python
status: draft
concept: "Running a network like software"
from_way: "pytest, a pull request, a pipeline, and a rollback to the previous image."
native_way: "The same discipline for routes and rules: checks before, small steps, and a way back that does not need the network."
sensei_tip: "Python is the language of network automation: Ansible, Nornir, NAPALM and the pybatfish client are all in it."
---

| Python | On the network |
| --- | --- |
| `pytest` over `ipaddress` objects | check overlaps before the change |
| NAPALM `compare_config()` | `git diff` for a router |
| Alembic `downgrade` | the way back, written in advance |
| `logging` against `metrics` | flow records against counters |
