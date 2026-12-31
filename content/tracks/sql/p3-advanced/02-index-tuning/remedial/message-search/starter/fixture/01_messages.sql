-- 100 000 generated messages, always the same. The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE messages (
    id      bigint PRIMARY KEY,
    chat_id integer NOT NULL,
    sent_at timestamptz NOT NULL,
    flagged boolean NOT NULL,
    body    text NOT NULL
);

-- 1000 chats; one message every 5 minutes from January 2026.
INSERT INTO messages (id, chat_id, sent_at, flagged, body)
SELECT i, 1 + (i * 7919) % 1000, TIMESTAMPTZ '2026-01-01 00:00+00' + i * INTERVAL '5 minutes',
       i % 500 = 0, 'message ' || i
FROM generate_series(1, 100000) AS i;

CREATE INDEX messages_sent_at ON messages (sent_at);
