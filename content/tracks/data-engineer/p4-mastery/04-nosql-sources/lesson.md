# NoSQL Databases as Data Sources and Sinks

Most of this track assumed relational sources and a warehouse at the end. Real platforms also
read from and write to **NoSQL** databases: product catalogues in MongoDB, sessions and counters
in Redis or DynamoDB, events in Cassandra, relationships in Neo4j, metrics in a time-series
store. A data engineer needs to know how each family stores data, how to extract from it without
hurting it, and how to turn its shapes into tables.

## The families

| Family | Data model | Examples | Good for | Watch out for |
| --- | --- | --- | --- | --- |
| **Document** | JSON-like documents with nested objects and arrays, grouped in collections | MongoDB, Couchbase, Firestore, Cosmos DB | aggregates read and written together (an order with its lines) | schemas drift per document; joins are expensive |
| **Key-value** | opaque values by key | Redis, DynamoDB (also document-ish), Memcached | caches, sessions, counters, lookups by id | no queries beyond the key; often not durable (cache) |
| **Wide-column** | rows by partition key, sorted by clustering columns | Cassandra, ScyllaDB, HBase, Bigtable | huge write volumes, time-ordered events per entity | queries must follow the key design; no ad hoc analytics |
| **Graph** | nodes and relationships with properties | Neo4j, Amazon Neptune, Memgraph | traversals: fraud rings, recommendations, lineage | hard to scale writes; exporting graphs to tables |
| **Time series** | measurements by series and time | InfluxDB, TimescaleDB, Prometheus | metrics, IoT, downsampling and retention | high cardinality of series |
| **Search** | inverted indexes over documents | Elasticsearch, OpenSearch | full-text search, log analytics | not a system of record |

**Model by access pattern.** Relational modelling normalises first and queries later; NoSQL
modelling starts from the queries. Data that is read together is stored together (embedding),
duplicated across items when needed, and keyed so each query hits one partition. DynamoDB's
single-table design and Cassandra's "one table per query" are the extreme versions. That is why
NoSQL data rarely arrives in an analytics-friendly shape.

**Consistency.** The **CAP theorem** says that during a network partition a distributed store
must choose between consistency and availability; **PACELC** adds that even without partitions
it trades latency against consistency. Many NoSQL stores are eventually consistent by default
(DynamoDB eventually consistent reads, Cassandra with consistency level ONE), and offer stronger
modes at a cost. **BASE** (basically available, soft state, eventual consistency) is the usual
contrast with ACID.

## Extracting from NoSQL

- **Never scan the production cluster in business hours** if you can avoid it. Prefer:
  - **change streams / CDC**: MongoDB change streams, DynamoDB Streams, Cassandra CDC, Debezium
    connectors for MongoDB and Cassandra;
  - **managed exports**: DynamoDB export to S3 (point in time, no read capacity used), MongoDB
    Atlas Data Federation or backups;
  - **secondary nodes** or analytics nodes for batch reads.
- **Incremental loads** need a monotonic field (an `updated_at` with an index, or the change
  stream's resume token) exactly as with relational sources; deletes only show up in change
  streams or with soft-delete flags.
- **Schemas drift.** Two documents in one collection can have different fields and types. Land
  the raw JSON first (bronze), then infer and enforce a schema in the next layer, with a data
  contract for the fields you depend on.

## From documents to tables

Flattening rules used by most tools (Fivetran, Airbyte, Snowflake `FLATTEN`, BigQuery `UNNEST`,
Spark `explode`):

- Nested objects become **columns with a path**: `address.city`.
- Arrays of objects become **child tables** with a key back to the parent and the position:
  `orders__items(_parent_id, _index, sku, qty)`.
- Arrays of scalars become child tables with a `value` column, or stay as array columns in
  engines that support them.
- **Type conflicts** (`price` is a number in one document and a string in another) widen to the
  most general type, usually int → float → string, and are reported.
- Keep the raw document too, so a new field can be added later without re-extracting.

The kata after this lesson implements exactly these rules.

## Writing to NoSQL

Pipelines also **serve** data from NoSQL: features for an online model in Redis or DynamoDB,
search indexes in Elasticsearch, aggregates for an app in MongoDB. Write idempotently (upserts by
key), respect capacity limits with batching and back-off, and version what you serve so a bad
load can be rolled back by switching an alias.

## Summary

- Know the families and what each is good at; NoSQL is modelled by access pattern and is often
  eventually consistent.
- Extract with change streams, exports or replicas, incrementally, and land raw JSON first.
- Flatten documents into columns and child tables with explicit type widening, keeping the raw
  data.
- When serving data into NoSQL, write idempotently and version the load.

## Further reading

- Martin Kleppmann, *Designing Data-Intensive Applications*, 2nd edition (O'Reilly, 2026), chapters on data models and replication
- MongoDB, "Change Streams": <https://www.mongodb.com/docs/manual/changestreams/>
- AWS, "DynamoDB data export to Amazon S3": <https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/S3DataExport.HowItWorks.html>
- Apache Cassandra, "Data modeling": <https://cassandra.apache.org/doc/latest/cassandra/developing/data-modeling/index.html>
- Snowflake, "FLATTEN": <https://docs.snowflake.com/en/sql-reference/functions/flatten>
- Debezium MongoDB connector: <https://debezium.io/documentation/reference/stable/connectors/mongodb.html>
