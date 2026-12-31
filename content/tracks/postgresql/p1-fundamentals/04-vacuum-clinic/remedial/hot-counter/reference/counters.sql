CREATE TABLE counters (
    page_id    bigint PRIMARY KEY,
    views      bigint NOT NULL,
    updated_at timestamptz NOT NULL
) WITH (fillfactor = 70);
