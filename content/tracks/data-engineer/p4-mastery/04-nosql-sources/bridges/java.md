---
from: java
status: draft
concept: "NoSQL for data engineers"
from_way: "JPA entities on a relational database, and NoSQL only through Spring Data repositories."
native_way: "Know the store's model and read it the way it is meant to be read: change streams, exports, partition-key queries."
sensei_tip: "Spring Data MongoDB's ChangeStreamOptions with a resume token gives you an incremental extractor that survives restarts, the same idea as a CDC offset."
---

| Java | Data engineering view |
| --- | --- |
| Spring Data MongoDB | documents and change streams |
| DataStax Java driver | partition-key reads from Cassandra |
| AWS SDK DynamoDB | exports to S3, Streams |
| JPA normalisation | NoSQL modelling by access pattern |
