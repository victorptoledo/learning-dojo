-- The server is at 87 of its 97 client connections, and the web team wants to double its
-- instances. The agent saved pg_stat_activity every 10 seconds from 02:50 to 03:00 (client
-- backends only), and the server's settings.

SELECT setseed(0.33);

CREATE TABLE activity_samples (
    captured_at      timestamptz NOT NULL,
    pid              integer NOT NULL,
    application_name text NOT NULL,
    state            text NOT NULL,          -- active, idle, idle in transaction
    xact_start       timestamptz,            -- NULL outside a transaction
    state_change     timestamptz NOT NULL,
    query            text NOT NULL,
    PRIMARY KEY (captured_at, pid)
);

CREATE TABLE server_settings (name text PRIMARY KEY, setting integer NOT NULL);
INSERT INTO server_settings VALUES ('max_connections', 100), ('superuser_reserved_connections', 3),
    ('reserved_connections', 0);

-- 61 samples. The web app holds 60 connections, a few active at a time; the worker 20, busy at
-- the top of each minute; reports 5, mostly idle. Two sessions of the admin tool and one of
-- the worker sit "idle in transaction".
INSERT INTO activity_samples
SELECT t, pid, app,
       CASE WHEN busy THEN 'active' ELSE 'idle' END,
       CASE WHEN busy THEN t - interval '200 milliseconds' END,
       t - CASE WHEN busy THEN interval '200 milliseconds' ELSE interval '3 seconds' END,
       CASE WHEN busy THEN 'SELECT ...' ELSE 'COMMIT' END
FROM generate_series(0, 60) AS s,
     LATERAL (SELECT timestamptz '2026-12-11 02:50+00' + s * interval '10 seconds') AS x(t),
     LATERAL (
         SELECT 1000 + c, 'web', c < 3 + (s % 5) FROM generate_series(1, 60) AS c
         UNION ALL
         SELECT 2000 + c, 'worker', s % 6 = 0 AND c <= 12 FROM generate_series(1, 20) AS c
         UNION ALL
         SELECT 3000 + c, 'reports', s BETWEEN 30 AND 32 AND c = 1 FROM generate_series(1, 5) AS c
     ) AS conn(pid, app, busy);

-- The worker's session 2007 began a transaction at 02:58:00 and stopped talking at 02:58:05.
UPDATE activity_samples
SET state = 'idle in transaction', xact_start = '2026-12-11 02:58:00+00', state_change = '2026-12-11 02:58:05+00',
    query = 'UPDATE jobs SET status = ''running'' WHERE id = 991'
WHERE pid = 2007 AND captured_at >= '2026-12-11 02:58:10+00';

-- The admin tool: one session idle in a transaction since 02:51, one for 30 seconds.
INSERT INTO activity_samples
SELECT t, 4001, 'admin', 'idle in transaction', '2026-12-11 02:50:58+00', '2026-12-11 02:51:00+00', 'SELECT * FROM accounts FOR UPDATE'
FROM generate_series(timestamptz '2026-12-11 02:51:00+00', '2026-12-11 03:00:00+00', interval '10 seconds') AS t;
INSERT INTO activity_samples
SELECT t, 4002, 'admin', 'idle in transaction', '2026-12-11 02:59:28+00', '2026-12-11 02:59:30+00', 'BEGIN'
FROM generate_series(timestamptz '2026-12-11 02:59:30+00', '2026-12-11 03:00:00+00', interval '10 seconds') AS t;
