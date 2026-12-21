-- Stage 4 contract: idle_in_transaction.sql, pool_sizing.sql and connection_budget.sql read the
-- connection samples.

SELECT dojo.query_eq(
    'the sessions idle in a transaction for over a minute, the oldest transaction first',
    'idle_in_transaction.sql',
    $$VALUES (4001, 'admin', 540, 542, 'SELECT * FROM accounts FOR UPDATE'),
             (2007, 'worker', 115, 120, 'UPDATE jobs SET status = ''running'' WHERE id = 991')$$,
    ordered => true
);

SELECT dojo.script_eq(
    'only the last sample counts',
    NULL,
    $$SELECT pid FROM idle ORDER BY pid$$,
    $$VALUES (4001)$$,
    setup => $$DELETE FROM activity_samples WHERE pid = 2007 AND captured_at = '2026-12-11 03:00+00';
               SELECT oncall_test.as_view('idle_in_transaction.sql', 'idle')$$
);

SELECT dojo.query_eq(
    'pool sizes from the busy sessions of every sample',
    'pool_sizing.sql',
    $$VALUES ('admin', 2, 2, 2, 3),
             ('reports', 5, 1, 0, 2),
             ('web', 60, 6, 6, 8),
             ('worker', 20, 12, 12, 15)$$,
    ordered => true
);

SELECT dojo.script_eq(
    'samples where an application had no session count as zero',
    NULL,
    $$SELECT application_name, p95_busy, pool_size FROM sizing WHERE application_name = 'batch'$$,
    $$VALUES ('batch', 0, 2)$$,
    setup => $$INSERT INTO activity_samples
               SELECT t, 5001, 'batch', 'active', t, t, 'COPY ...'
               FROM generate_series(timestamptz '2026-12-11 02:50+00', '2026-12-11 02:50:20+00', interval '10 seconds') AS t;
               SELECT oncall_test.as_view('pool_sizing.sql', 'sizing')$$
);

SELECT dojo.query_eq(
    'the pools need a third of today''s peak',
    'connection_budget.sql',
    $$VALUES (97, 87, 28, true)$$
);

SELECT dojo.script_eq(
    'connections reserved for monitoring are not available to the pools',
    NULL,
    $$SELECT available, fits FROM budget$$,
    $$VALUES (92, true)$$,
    setup => $$UPDATE server_settings SET setting = 5 WHERE name = 'reserved_connections';
               SELECT oncall_test.as_view('connection_budget.sql', 'budget')$$
);

SELECT dojo.script_eq(
    'a smaller server shows when the pools no longer fit',
    NULL,
    $$SELECT available, fits FROM budget$$,
    $$VALUES (22, false)$$,
    setup => $$UPDATE server_settings SET setting = 25 WHERE name = 'max_connections';
               SELECT oncall_test.as_view('connection_budget.sql', 'budget')$$
);
