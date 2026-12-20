-- Turns events into a table partitioned by month, keeping every row. The dojo runs the file in
-- one transaction; in production, wrap it in BEGIN and COMMIT.

ALTER TABLE events RENAME TO events_old;

CREATE TABLE events (
    id         bigint NOT NULL,
    tenant_id  integer NOT NULL,
    kind       text NOT NULL,
    created_at timestamptz NOT NULL,
    payload    jsonb NOT NULL DEFAULT '{}',
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);

CREATE TABLE events_default PARTITION OF events DEFAULT;

-- Creates the monthly partitions from the month of `since` to the month of `through`, and
-- returns how many it created: running it again creates none.
CREATE FUNCTION ensure_partitions(since date, through date) RETURNS integer
LANGUAGE plpgsql AS $$
DECLARE
    month date := date_trunc('month', since);
    created integer := 0;
    name text;
BEGIN
    IF through < since THEN
        RAISE EXCEPTION 'through (%) is before since (%)', through, since USING ERRCODE = '22023';
    END IF;
    WHILE month <= through LOOP
        name := format('events_%s', to_char(month, 'YYYY_MM'));
        IF to_regclass(name) IS NULL THEN
            EXECUTE format(
                'CREATE TABLE %I PARTITION OF events FOR VALUES FROM (%L) TO (%L)',
                name, month::timestamptz, (month + interval '1 month')::timestamptz);
            created := created + 1;
        END IF;
        month := month + interval '1 month';
    END LOOP;
    RETURN created;
END
$$;

SELECT ensure_partitions('2026-01-01', '2026-06-30');

INSERT INTO events (id, tenant_id, kind, created_at, payload)
SELECT id, tenant_id, kind, created_at, payload FROM events_old;

-- The identity's sequence goes with the old table; new rows get ids from a new one that
-- continues after the old ids.
DROP TABLE events_old;
CREATE SEQUENCE events_id_seq OWNED BY events.id;
SELECT setval('events_id_seq', (SELECT max(id) FROM events));
ALTER TABLE events ALTER COLUMN id SET DEFAULT nextval('events_id_seq');
