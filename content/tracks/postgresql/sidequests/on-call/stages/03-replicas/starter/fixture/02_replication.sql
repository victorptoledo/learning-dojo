-- Last night's replication, sampled every minute from 02:00 to 02:10 by the monitoring agent:
-- pg_current_wal_lsn() on the primary, and pg_stat_replication (one row per connected standby).

CREATE TABLE primary_samples (
    captured_at timestamptz PRIMARY KEY,
    current_lsn pg_lsn NOT NULL
);

CREATE TABLE replication_samples (
    captured_at      timestamptz NOT NULL,
    application_name text NOT NULL,
    state            text NOT NULL,
    sent_lsn         pg_lsn NOT NULL,
    write_lsn        pg_lsn NOT NULL,
    flush_lsn        pg_lsn NOT NULL,
    replay_lsn       pg_lsn NOT NULL,
    sync_state       text NOT NULL,
    PRIMARY KEY (captured_at, application_name)
);

-- The primary writes 8 MB of WAL a minute, and 64 MB between 02:06 and 02:07 (a bulk import).
INSERT INTO primary_samples
SELECT t, ('0/' || to_hex(1073741824 + m * 8388608 + CASE WHEN m >= 7 THEN 58720256 ELSE 0 END))::pg_lsn
FROM generate_series(0, 10) AS m, LATERAL (SELECT timestamptz '2026-12-10 02:00+00' + m * interval '1 minute') AS x(t);

-- replica-a keeps up; replica-b falls behind during the import and catches up slowly;
-- replica-c stops replaying at 02:04 (a long query on it holds replay) while it still
-- receives WAL; replica-d disconnects after 02:05; analytics streams asynchronously and is
-- 20 MB behind all night.
INSERT INTO replication_samples
SELECT p.captured_at, r.name, 'streaming',
       p.current_lsn - r.sent_behind, p.current_lsn - r.sent_behind - r.write_behind,
       p.current_lsn - r.sent_behind - r.write_behind, r.replay, r.sync_state
FROM primary_samples AS p
CROSS JOIN LATERAL (SELECT extract(epoch FROM p.captured_at - timestamptz '2026-12-10 02:00+00')::int / 60 AS m) AS minute
CROSS JOIN LATERAL (VALUES
    ('replica-a', 0::numeric, 0::numeric, p.current_lsn - 4096, 'sync'),
    ('replica-b', 0, 0, p.current_lsn - CASE WHEN minute.m < 7 THEN 8192 ELSE (62914560 - (minute.m - 7) * 12582912)::numeric END, 'async'),
    ('replica-c', 0, 0, CASE WHEN minute.m < 4 THEN p.current_lsn - 4096 ELSE '0/417FF000'::pg_lsn END, 'async'),
    ('replica-d', 0, 0, p.current_lsn - 4096, 'async'),
    ('analytics', 20971520, 0, p.current_lsn - 20971520, 'async')
) AS r(name, sent_behind, write_behind, replay, sync_state)
WHERE NOT (r.name = 'replica-d' AND minute.m > 5);
