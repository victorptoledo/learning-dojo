---
from: python
status: draft
concept: "Database roles and privileges"
from_way: "One DATABASE_URL with the owner's credentials for Django or SQLAlchemy and Alembic."
native_way: "A migration role for `migrate` or `alembic upgrade`, and a least-privilege role for the running app."
sensei_tip: "Run `manage.py migrate` with a different DATABASE_URL than the web process; the web role then cannot alter tables even if someone finds an injection."
---

| Python | Database |
| --- | --- |
| Alembic / Django migrations | owner role |
| the app's engine | `app` role |
| a read replica for notebooks | `reporting` role |
