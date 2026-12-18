---
from: python
status: draft
concept: "NoSQL for data engineers"
from_way: "pymongo find() over the whole collection into pandas."
native_way: "Incremental extraction with change streams or exports, raw JSON landed first, then flattening with explicit rules."
sensei_tip: "pandas.json_normalize(docs, record_path='items', meta=['_id']) is the quick version of the child-table rule; for production, write the rules down so drift is reported, not silently absorbed."
---

| Python | Data engineering view |
| --- | --- |
| pymongo `watch()` | change streams with resume tokens |
| boto3 `export_table_to_point_in_time` | DynamoDB export |
| `pandas.json_normalize` | flattening |
| redis-py | snapshots or events, never the system of record |
