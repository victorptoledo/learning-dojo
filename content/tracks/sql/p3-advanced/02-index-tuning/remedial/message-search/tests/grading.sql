SELECT dojo.script_ok(
    'the latest messages of a chat come from an index in order',
    'indexes.sql',
    $$SELECT dojo.plan($q$SELECT id, sent_at FROM messages WHERE chat_id = 7 ORDER BY sent_at DESC LIMIT 20$q$)
             !~ '(Seq Scan|Sort|Filter)'
         AND current_setting('enable_seqscan') = 'on' AND current_setting('enable_sort') = 'on'$$,
    'the plan still scans, filters or sorts: the column with = comes first, then the column of ORDER BY',
    after => 'ANALYZE'
);

SELECT dojo.script_ok(
    'the oldest flagged messages come from an index in order',
    'indexes.sql',
    $$SELECT dojo.plan($q$SELECT id, sent_at FROM messages WHERE flagged ORDER BY sent_at LIMIT 20$q$)
             !~ '(Seq Scan|Sort|Filter)'
         AND current_setting('enable_seqscan') = 'on' AND current_setting('enable_sort') = 'on'$$,
    'the plan still reads messages that are not flagged',
    after => 'ANALYZE'
);

SELECT dojo.script_ok(
    'one of the two indexes holds only flagged messages',
    'indexes.sql',
    $$SELECT count(*) = 2 AND min(pg_relation_size(indexrelid)) < 100000
      FROM pg_index WHERE indrelid = 'messages'::regclass AND NOT indisprimary
       AND indexrelid <> 'messages_sent_at'::regclass$$,
    'want exactly two new indexes, and the one for the moderator must be partial'
);

SELECT dojo.query_eq(
    'includes the first midnight and leaves out the next one',
    'one_day.sql',
    $$SELECT count(*) FROM messages WHERE sent_at::date = DATE '2026-03-10'$$,
    setup => $$INSERT INTO messages VALUES
        (100001, 1, '2026-03-10 00:00:00+00', false, 'in'),
        (100002, 1, '2026-03-10 23:59:59.999999+00', false, 'in'),
        (100003, 1, '2026-03-11 00:00:00+00', false, 'out'),
        (100004, 1, '2026-03-09 23:59:59.999999+00', false, 'out')$$
);

SELECT dojo.script_ok(
    'the count of a day uses the index on sent_at',
    NULL,
    $$SELECT dojo.plan(dojo.sql_of('one_day.sql')) LIKE '%messages_sent_at%'$$,
    'the plan does not use messages_sent_at: compare the bare column with a range',
    setup => 'ANALYZE messages'
);
