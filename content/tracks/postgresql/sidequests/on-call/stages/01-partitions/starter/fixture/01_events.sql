-- A SaaS product's event log: 240,000 events from January to June 2026 in one plain table,
-- generated the same way on every check (setseed). It has grown too big to vacuum and to
-- clean up; partitioning it by month is your first on-call task.

SELECT setseed(0.17);

CREATE TABLE events (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id  integer NOT NULL,
    kind       text NOT NULL,
    created_at timestamptz NOT NULL,
    payload    jsonb NOT NULL DEFAULT '{}'
);

INSERT INTO events (tenant_id, kind, created_at, payload)
SELECT 1 + (random() * 199)::int,
       (ARRAY['login', 'view', 'click', 'purchase', 'logout'])[1 + (random() * 4)::int],
       timestamptz '2026-01-01 00:00:00+00' + (random() * (timestamptz '2026-07-01' - timestamptz '2026-01-01')),
       jsonb_build_object('n', n)
FROM generate_series(1, 240000) AS n;
