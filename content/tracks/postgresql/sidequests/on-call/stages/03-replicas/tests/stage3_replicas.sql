-- Stage 3 contract: replica_status.sql and lag_history.sql read the night's replication samples.

SELECT dojo.query_eq(
    'every standby''s status, the worst first',
    'replica_status.sql',
    $$VALUES ('replica-c', 117444608, '112 MB', 'stalled'),
             ('replica-d', NULL, NULL, 'disconnected'),
             ('replica-b', 25165824, '24 MB', 'lagging'),
             ('analytics', 20971520, '20 MB', 'lagging'),
             ('replica-a', 4096, '4096 bytes', 'ok')$$,
    ordered => true
);

SELECT dojo.script_eq(
    'a standby that catches up is ok again',
    NULL,
    $$SELECT application_name, status FROM status WHERE application_name = 'replica-b'$$,
    $$VALUES ('replica-b', 'ok')$$,
    setup => $$UPDATE replication_samples SET replay_lsn = (SELECT current_lsn FROM primary_samples p
                    WHERE p.captured_at = replication_samples.captured_at)
               WHERE application_name = 'replica-b' AND captured_at = '2026-12-10 02:10+00';
               SELECT oncall_test.as_view('replica_status.sql', 'status')$$
);

SELECT dojo.script_eq(
    'an idle primary is not a stalled standby',
    NULL,
    $$SELECT application_name, status FROM status ORDER BY application_name$$,
    $$VALUES ('analytics', 'ok'), ('replica-a', 'ok')$$,
    setup => $$DELETE FROM replication_samples WHERE application_name NOT IN ('replica-a', 'analytics');
               UPDATE primary_samples SET current_lsn = '0/50000000';
               UPDATE replication_samples SET replay_lsn = '0/50000000';
               SELECT oncall_test.as_view('replica_status.sql', 'status')$$
);

SELECT dojo.script_eq(
    'the history has a row per standby and sample',
    NULL,
    $$SELECT application_name, count(*), count(lag_change), count(replay_bytes_per_second)
      FROM history GROUP BY application_name ORDER BY application_name$$,
    $$VALUES ('analytics', 11, 10, 10), ('replica-a', 11, 10, 10), ('replica-b', 11, 10, 10),
             ('replica-c', 11, 10, 10), ('replica-d', 6, 5, 5)$$,
    setup => $$SELECT oncall_test.as_view('lag_history.sql', 'history')$$
);

SELECT dojo.script_eq(
    'the import shows in replica-b''s lag, its change and its replay rate',
    NULL,
    $$SELECT to_char(captured_at, 'HH24:MI'), lag_bytes, lag_change, replay_bytes_per_second
      FROM history WHERE application_name = 'replica-b' AND captured_at BETWEEN '2026-12-10 02:06+00' AND '2026-12-10 02:08+00'
      ORDER BY captured_at$$,
    $$VALUES ('02:06', 8192, 0, 139810),
             ('02:07', 62914560, 62906368, 70042),
             ('02:08', 50331648, -12582912, 349525)$$,
    ordered => true,
    setup => $$SELECT oncall_test.as_view('lag_history.sql', 'history')$$
);

SELECT dojo.script_eq(
    'a stalled standby replays nothing',
    NULL,
    $$SELECT min(replay_bytes_per_second), max(replay_bytes_per_second)
      FROM history WHERE application_name = 'replica-c' AND captured_at > '2026-12-10 02:04+00'$$,
    $$VALUES (0, 0)$$,
    setup => $$SELECT oncall_test.as_view('lag_history.sql', 'history')$$
);

SELECT dojo.script_ok(
    'the history comes in standby and time order',
    NULL,
    $$SELECT array_agg(application_name || captured_at ORDER BY n) = array_agg(application_name || captured_at ORDER BY application_name, captured_at)
      FROM (SELECT application_name, captured_at, row_number() OVER () AS n FROM history) AS h$$,
    'lag_history.sql should be ordered by application_name, then captured_at',
    setup => $$SELECT oncall_test.as_view('lag_history.sql', 'history')$$
);
