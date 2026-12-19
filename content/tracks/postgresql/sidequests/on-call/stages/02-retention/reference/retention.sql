-- Retention: monthly partitions are dropped whole instead of deleting rows, and each drop is logged.

CREATE TABLE archive_log (
    partition  text PRIMARY KEY,
    rows       bigint NOT NULL,
    dropped_at timestamptz NOT NULL DEFAULT now()
);

-- Detaches and drops every monthly partition of events that ends on or before `cutoff` (the
-- first day of a month), oldest first, and returns their names. The default partition stays.
CREATE FUNCTION drop_partitions_before(cutoff date) RETURNS SETOF text
LANGUAGE plpgsql AS $$
DECLARE
    part record;
    n bigint;
BEGIN
    IF cutoff IS NULL OR cutoff <> date_trunc('month', cutoff)::date THEN
        RAISE EXCEPTION 'cutoff must be the first day of a month, got %', cutoff USING ERRCODE = '22023';
    END IF;
    FOR part IN
        SELECT c.oid::regclass AS rel, c.relname AS name
        FROM pg_inherits i JOIN pg_class c ON c.oid = i.inhrelid
        WHERE i.inhparent = 'events'::regclass
          AND c.relname ~ '^events_\d{4}_\d{2}$'
          AND (to_date(substr(c.relname, 8), 'YYYY_MM') + interval '1 month')::date <= cutoff
        ORDER BY c.relname
    LOOP
        EXECUTE format('SELECT count(*) FROM %s', part.rel) INTO n;
        EXECUTE format('ALTER TABLE events DETACH PARTITION %s', part.rel);
        EXECUTE format('DROP TABLE %s', part.rel);
        INSERT INTO archive_log (partition, rows) VALUES (part.name, n);
        RETURN NEXT part.name;
    END LOOP;
END
$$;
