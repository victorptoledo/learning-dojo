-- Other sessions, opened with dblink, play the rest of the office.
CREATE EXTENSION IF NOT EXISTS dblink;

-- Opens a session called app and runs sql in it. With wait_for_lock, returns once it waits for a lock.
CREATE FUNCTION pg_temp.session(app text, sql text, wait_for_lock boolean DEFAULT false) RETURNS void
LANGUAGE plpgsql AS $$
BEGIN
    IF NOT app = ANY (coalesce(dblink_get_connections(), '{}')) THEN
        PERFORM dblink_connect(app, format('host=/tmp dbname=dojo user=dojo application_name=%s', app));
    END IF;
    IF NOT wait_for_lock THEN
        PERFORM dblink_exec(app, sql);
        RETURN;
    END IF;
    PERFORM dblink_send_query(app, sql);
    FOR i IN 1 .. 100 LOOP
        PERFORM pg_stat_clear_snapshot();  -- pg_stat_activity is read once per transaction otherwise
        IF EXISTS (SELECT 1 FROM pg_stat_activity WHERE application_name = app AND wait_event_type = 'Lock') THEN
            RETURN;
        END IF;
        PERFORM pg_sleep(0.05);
    END LOOP;
    RAISE EXCEPTION 'test setup: % never waited for a lock', app;
END
$$;

-- Ends every other session, so the next test starts clean.
CREATE FUNCTION pg_temp.close_sessions() RETURNS void LANGUAGE plpgsql AS $$
DECLARE
    name text;
BEGIN
    FOREACH name IN ARRAY coalesce(dblink_get_connections(), '{}') LOOP
        PERFORM dblink_disconnect(name);
    END LOOP;
    FOR i IN 1 .. 100 LOOP
        PERFORM pg_stat_clear_snapshot();
        EXIT WHEN NOT EXISTS (SELECT 1 FROM pg_stat_activity
                              WHERE pid <> pg_backend_pid() AND backend_type = 'client backend');
        PERFORM pg_sleep(0.05);
    END LOOP;
END
$$;

-- scanner and copier share a lock on row 1; laptop wants to change it.
SELECT pg_temp.session('scanner', 'BEGIN');
SELECT pg_temp.session('scanner', 'CREATE TEMP TABLE s AS SELECT id FROM printers WHERE id = 1 FOR SHARE');
SELECT pg_temp.session('copier', 'BEGIN');
SELECT pg_temp.session('copier', 'UPDATE printers SET paper = 0 WHERE id = 2');
SELECT pg_temp.session('laptop', 'BEGIN');
SELECT pg_temp.session('laptop', 'UPDATE printers SET paper = 0 WHERE id = 1', true);
SELECT dojo.query_eq(
    'only the session that waits is listed',
    'waiting.sql',
    $$VALUES ('laptop', 1)$$,
    ordered => true
);

SELECT pg_temp.session('admin', 'BEGIN');
SELECT pg_temp.session('admin', 'ALTER TABLE printers ADD COLUMN x integer', true);
SELECT dojo.query_eq(
    'counts every blocker',
    'waiting.sql',
    $$VALUES ('admin', 3), ('laptop', 1)$$,
    ordered => true
);

SELECT dojo.script_fails(
    'the migration gives up while the table is busy',
    NULL,
    $$SELECT dojo.run_file('add_column.sql')$$,
    '55P03',
    'it must stop after 1 second with lock_timeout',
    setup => $$SET LOCAL statement_timeout = '5s'$$
);
SELECT pg_temp.close_sessions();

SELECT dojo.query_eq(
    'nobody waits in a quiet office',
    'waiting.sql',
    $$SELECT 'x', 1 WHERE false$$
);

SELECT dojo.script_ok(
    'adds the column when the table is free',
    'add_column.sql',
    $$SELECT EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = 'printers'::regclass AND attname = 'location'
                     AND atttypid = 'text'::regtype)
         AND current_setting('lock_timeout') = '1s'$$,
    'want the column location text and lock_timeout = 1s'
);

SELECT pg_temp.session('other', 'BEGIN');
SELECT pg_temp.session('other', 'DO $q$ BEGIN PERFORM pg_advisory_xact_lock(7); END $q$');
SELECT dojo.query_eq(
    'says false at once when somebody holds the lock',
    'one_at_a_time.sql',
    $$VALUES (false)$$,
    setup => $$SET LOCAL statement_timeout = '2s'$$
);
SELECT pg_temp.close_sessions();

SELECT dojo.script_ok(
    'the advisory lock belongs to the transaction',
    'one_at_a_time.sql',
    $$SELECT NOT pg_advisory_unlock(7)$$,
    'a session lock outlives the transaction: use the xact variant',
    setup => $$SET LOCAL client_min_messages = error$$
);
