---
from: python
status: draft
concept: "Objectives beyond the simple case"
from_way: "assert df.notna().all() at the end of a job."
native_way: "The share of records that pass, over a month, with a budget."
sensei_tip: "A data check that must be 100% will be switched off. Give it an objective, and alert on the trend."
---

| Python world | SLOs |
| --- | --- |
| an assert in a pipeline | correctness SLI |
| Airflow deadline | on-time SLI |
| max(updated_at) | freshness |
| len(df) == expected | coverage |
