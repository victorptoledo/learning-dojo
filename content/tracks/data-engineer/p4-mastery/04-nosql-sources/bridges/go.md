---
from: go
status: draft
concept: "NoSQL for data engineers"
from_way: "Writing services that use one NoSQL store as their whole database."
native_way: "Extractors that read change streams or exports and land raw JSON, with flattening in the next layer."
sensei_tip: "The mongo-go-driver's ChangeStream with ResumeAfter, plus a small offset table, is a complete incremental extractor in a few dozen lines."
---

| Go | Data engineering view |
| --- | --- |
| mongo-go-driver | change streams |
| gocql | Cassandra partitions |
| aws-sdk-go-v2 dynamodb | exports and streams |
| `encoding/json` into `map[string]any` | raw landing before flattening |
