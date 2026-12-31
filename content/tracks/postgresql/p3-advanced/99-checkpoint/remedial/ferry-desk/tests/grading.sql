GRANT USAGE ON SCHEMA dojo TO PUBLIC;

SELECT dojo.script_fails(
    'an unknown line is an error', 'crossings.sql',
    $$INSERT INTO crossings VALUES ('west', now(), 10)$$, '23514',
    'there must be no default partition'
);

SELECT dojo.script_fails(
    'a line departs once at a time', 'crossings.sql',
    $$INSERT INTO crossings VALUES ('north', '2026-01-01', 10), ('north', '2026-01-01', 20)$$, '23505',
    'primary key: line, departs_at'
);

SELECT dojo.script_fails(
    'refuses a second active pass in another case', 'indexes.sql',
    $$INSERT INTO passes VALUES (9, 'ADA@example.com', 'north', true)$$, '23505',
    'the same person has two active passes for north'
);

SELECT dojo.script_ok(
    'old passes and other lines are fine', 'indexes.sql',
    $$SELECT count(*) = 7 FROM passes$$,
    'only active passes of the same line are limited',
    after => $$INSERT INTO passes VALUES (9, 'ada@example.com', 'north', false), (10, 'ada@example.com', 'island', true),
                                         (11, 'bruno@example.com', 'north', true)$$
);

SELECT dojo.script_ok(
    'the closures at a moment come from an index', 'indexes.sql',
    $$SELECT dojo.plan($q$SELECT line FROM closures WHERE period @> timestamptz '2023-05-05 10:10+00'$q$) !~ 'Seq Scan'$$,
    'a B-tree does not serve @> on a range',
    after => 'ANALYZE closures'
);

SELECT dojo.script_eq(
    'web asks for a pass', 'public_api.sql',
    $$SELECT has_pass('ADA@example.com', 'north'), has_pass('bruno@example.com', 'north'), has_pass('x', 'north')$$,
    $$VALUES (true, false, false)$$,
    after => 'SET LOCAL ROLE web'
);

SELECT dojo.script_fails(
    'web reads no table', 'public_api.sql',
    $$SELECT * FROM passes$$, '42501', 'web must not have SELECT', after => 'SET LOCAL ROLE web'
);

SELECT dojo.script_fails(
    'nobody else may call it', 'public_api.sql',
    $$SELECT has_pass('ada@example.com', 'north')$$, '42501',
    'functions are open to PUBLIC until you revoke it',
    after => 'CREATE ROLE stranger; SET LOCAL ROLE stranger'
);

SELECT dojo.script_eq(
    'a temporary table does not trick it', 'public_api.sql',
    $$SELECT has_pass('mallory@example.com', 'north')$$, $$VALUES (false)$$,
    after => $$SET LOCAL ROLE web;
               CREATE TEMP TABLE passes AS SELECT 'mallory@example.com'::text AS email, 'north'::text AS line, true AS active$$
);

SELECT dojo.script_ok(
    'the function fixes its search_path', 'public_api.sql',
    $$SELECT prosecdef AND array_to_string(proconfig, ',') LIKE '%search_path=%' FROM pg_proc WHERE proname = 'has_pass'$$,
    'want SECURITY DEFINER with SET search_path'
);
