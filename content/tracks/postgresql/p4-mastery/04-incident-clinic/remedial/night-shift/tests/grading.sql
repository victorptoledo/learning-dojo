-- Other sessions, opened with dblink, play the rest of the depot.
CREATE EXTENSION IF NOT EXISTS dblink;
CREATE FUNCTION pg_temp.session(app text, sql text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    PERFORM dblink_connect(app, format('host=/tmp dbname=dojo user=dojo application_name=%s', app));
    PERFORM dblink_exec(app, sql);
END
$$;

SELECT pg_temp.session('scanner', 'BEGIN');
SELECT pg_temp.session('website', 'SET search_path = public');
SELECT pg_temp.session('import', 'BEGIN ISOLATION LEVEL REPEATABLE READ');
SELECT dojo.query_eq(
    'finds the transactions left open',
    'left_open.sql',
    $$VALUES ('import'), ('scanner')$$,
    ordered => true
);
SELECT dblink_exec('scanner', 'COMMIT');
SELECT dojo.query_eq(
    'a session that committed leaves the list',
    'left_open.sql',
    $$VALUES ('import')$$,
    ordered => true
);
SELECT dblink_disconnect('scanner'), dblink_disconnect('website'), dblink_disconnect('import');

SELECT dojo.query_eq(
    'exactly a quarter counts and small ones stay in the total',
    'slow_share.sql',
    $$VALUES ('b', 25.0, 25.00)$$,
    ordered => true,
    setup => $$DELETE FROM statements_snapshot; INSERT INTO statements_snapshot VALUES
        ('a', 1, 24, 1), ('b', 1, 25, 1), ('c', 1, 24, 1), ('d', 1, 24, 1), ('e', 1, 3, 1)$$
);

SELECT dojo.script_ok(
    'parcels go past the limit of smallint',
    'widen.sql',
    $$SELECT max(id) = 32769 AND count(*) = 5 FROM parcels$$,
    'the third new parcel should get the id 32769',
    after => $$INSERT INTO parcels (street) VALUES ('a'), ('b'), ('c')$$
);

SELECT dojo.script_ok(
    'the column and the sequence are bigint',
    'widen.sql',
    $$SELECT (SELECT data_type = 'bigint'::regtype AND max_value > 3000000000 FROM pg_sequences WHERE sequencename = 'parcels_id_seq')
         AND (SELECT atttypid = 'bigint'::regtype FROM pg_attribute WHERE attrelid = 'parcels'::regclass AND attname = 'id')$$,
    'widen both to bigint'
);

SELECT dojo.script_ok(
    'the old parcels keep their ids',
    'widen.sql',
    $$SELECT count(*) = 2 AND min(id) = 1 AND max(id) = 2 FROM parcels$$,
    'the rows must stay as they were'
);
