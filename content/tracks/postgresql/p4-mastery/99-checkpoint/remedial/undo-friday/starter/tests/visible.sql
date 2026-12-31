SELECT dojo.query_eq(
    'picks the last good backup',
    'pick_backup.sql',
    $$VALUES ('friday-night')$$
);
