SELECT dojo.query_eq(
    'finds the shows that replaced nothing',
    'not_a_replacement.sql',
    $$VALUES ('Hamlet'), ('Medea'), ('Tartuffe')$$,
    ordered => true
);
