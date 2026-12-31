# Film Night

Practice for *First Queries*. The table `films` (see `fixture/01_films.sql`) has `id`, `title`, `genre`,
`minutes` and `seen` (a `boolean`: `true` when you have watched it).

Write one query in each file:

| File | Returns | Order |
| --- | --- | --- |
| `to_watch.sql` | `title`, `minutes` of the films that you have **not** seen | shortest first; equal lengths by title |
| `weeknight.sql` | `title`, `genre` of the comedies **or** films of 90 minutes or less | by title |
| `genres_seen.sql` | each `genre` of the films you have seen, once | alphabetical |

Return exactly these columns, in this order.

Try your queries from the kata folder:

```bash
docker run -it --rm --network none -v "${PWD}:/work" dojo-sql play
```

Tools: `WHERE`, `NOT seen`, `OR`, `<=`, `ORDER BY a, b`, `SELECT DISTINCT`. Text goes between single quotes:
`genre = 'comedy'`.

Some hidden tests add films first, so answer the question instead of naming the films you see.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
