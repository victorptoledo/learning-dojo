CREATE INDEX messages_chat_sent ON messages (chat_id, sent_at);

CREATE INDEX messages_flagged ON messages (sent_at) WHERE flagged;
