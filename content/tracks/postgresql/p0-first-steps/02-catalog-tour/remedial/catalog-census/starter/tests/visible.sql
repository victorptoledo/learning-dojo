SELECT dojo.query_eq(
    'finds the tables without a primary key',
    'no_primary_key.sql',
    $$VALUES ('import_lines'::name), ('marks')$$,
    ordered => true
);
