SELECT dojo.query_eq(
    'ranks people inside their team',
    'team_podium.sql',
    $$VALUES ('blue', 'Dora', 12000, 1), ('blue', 'Fay', 10000, 2),
             ('red', 'Ada', 20000, 1), ('red', 'Bruno', 20000, 1)$$,
    ordered => true
);
