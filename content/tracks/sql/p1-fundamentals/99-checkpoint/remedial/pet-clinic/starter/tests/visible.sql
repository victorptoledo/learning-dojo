SELECT dojo.query_eq(
    'every pet with its latest visit',
    'last_seen.sql',
    $$VALUES ('Pixel', 'Ada', DATE '2026-10-16'), ('Mimi', 'Bruno', DATE '2026-10-01'),
             ('Rex', 'Bruno', DATE '2026-11-10'), ('Kiwi', 'Chen', NULL)$$,
    ordered => true
);
