-- One index on the parent: PostgreSQL creates it on every partition, now and later.
CREATE INDEX events_tenant_created_idx ON events (tenant_id, created_at)
