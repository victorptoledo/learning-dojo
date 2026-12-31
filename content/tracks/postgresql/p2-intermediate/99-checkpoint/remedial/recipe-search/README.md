# Recipe Search

Practice for *Checkpoint 2*. `fixture/01_recipes.sql` creates:

```text
recipes       (id, title, steps, info jsonb)     info: {"servings": 4, "diet": ["vegan"]}
title_history (recipe_id, old_title, new_title)
```

| File | Kind | Task |
| --- | --- | --- |
| `search.sql` | statements | Add the **stored generated** column `doc tsvector` over `title` and `steps` with the configuration `english`, and a GIN index on it |
| `find.sql` | query | The recipes that match `baked apples` (all the words, in any form) and are **vegan**: `id`, `title`, by id. The tests run `search.sql` first |
| `history.sql` | statements | A trigger: an `UPDATE` that **really changes** the title writes one row to `title_history` |
| `servings.sql` | statement | A function `servings_of(p_id integer) RETURNS integer` in `plpgsql`: the servings of a recipe. An unknown recipe raises SQLSTATE `P0002` (`no_data_found`) |

Tools: `to_tsvector('english', title || ' ' || steps)`, `GENERATED ALWAYS AS (...) STORED`,
`plainto_tsquery('english', 'baked apples')`, `info @> '{"diet": ["vegan"]}'`,
`AFTER UPDATE ... FOR EACH ROW WHEN (OLD.title IS DISTINCT FROM NEW.title)`,
`SELECT ... INTO STRICT` (raises `no_data_found` by itself).

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
