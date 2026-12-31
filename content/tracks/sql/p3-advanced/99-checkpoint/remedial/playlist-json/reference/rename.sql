UPDATE playlists
SET data = (data || '{"mood": "loud"}') - 'public',
    version = version + 1
WHERE id = 7
  AND version = 3
RETURNING id, version;
