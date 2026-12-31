SELECT p.name, song ->> 'title' AS title, (song ->> 'seconds')::integer AS seconds
FROM playlists AS p
CROSS JOIN LATERAL jsonb_array_elements(p.data -> 'songs') AS song
WHERE p.id BETWEEN 1 AND 5
  AND (song ->> 'seconds')::integer > 240
ORDER BY seconds DESC, title, p.name;
