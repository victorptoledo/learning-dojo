# Playlist

Practice for *Checkpoint 3*. `fixture/01_playlists.sql` creates 20 000 playlists:

```text
playlists (id, name, version integer, data jsonb)
data: {"mood": "calm", "public": true, "songs": [{"title": "Rain", "seconds": 200}, ...]}
```

| File | Kind | Task |
| --- | --- | --- |
| `index.sql` | one statement | `SELECT id FROM playlists WHERE data @> '{"mood": "rare"}'` reads the whole table. Create **one** index that serves it |
| `rename.sql` | one statement | Ana opened playlist 7 at **version 3**. Save the mood `"loud"` and remove the key `public`, keep **every other key**, and add 1 to `version`, but only if the playlist is still at version 3. Return `id`, `version`; no row when somebody saved first |
| `longest_songs.sql` | query | The songs of playlists 1 to 5: playlist `name`, song `title`, `seconds` as an integer; only songs above 240 seconds; longest first, then title, then name |

Tools: `CREATE INDEX ... USING gin (data)`, `data || '{"mood": "loud"}'`, `data - 'key'`,
`UPDATE ... WHERE id = 7 AND version = 3 RETURNING ...`, `jsonb_array_elements(data -> 'songs') AS song`,
`(song ->> 'seconds')::integer`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
