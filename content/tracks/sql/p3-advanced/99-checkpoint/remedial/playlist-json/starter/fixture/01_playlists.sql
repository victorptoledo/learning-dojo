-- 20 000 generated playlists, always the same. The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE playlists (
    id      integer PRIMARY KEY,
    name    text NOT NULL,
    version integer NOT NULL,
    data    jsonb NOT NULL
);

INSERT INTO playlists (id, name, version, data)
SELECT i, 'List ' || i, 3,
       jsonb_build_object(
           'mood', CASE WHEN i % 5000 = 0 THEN 'rare' ELSE (ARRAY['calm', 'happy', 'sad'])[1 + i % 3] END,
           'public', i % 2 = 0,
           'songs', '[]'::jsonb)
FROM generate_series(1, 20000) AS i;

UPDATE playlists SET name = 'Morning',
    data = data || '{"songs": [{"title": "Rain", "seconds": 200}, {"title": "Sun", "seconds": 310}]}' WHERE id = 1;
UPDATE playlists SET name = 'Evening',
    data = data || '{"songs": [{"title": "Moon", "seconds": 310}, {"title": "Star", "seconds": 240}, {"title": "Fog", "seconds": 1000}]}'
WHERE id = 2;
UPDATE playlists SET data = data || '{"songs": [{"title": "Epic", "seconds": 5000}]}' WHERE id = 6;
UPDATE playlists SET data = data || '{"cover": "blue.png", "songs": [{"title": "Rain", "seconds": 200}]}' WHERE id = 7;
