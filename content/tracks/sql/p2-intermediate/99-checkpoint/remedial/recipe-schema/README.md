# Recipe Schema

Practice for *Checkpoint 2*. A cook keeps recipes in a spreadsheet that repeats itself:

```text
recipe   | minutes | ingredient | vegan | grams
Pancakes | 20      | flour      | yes   | 200
Pancakes | 20      | egg        | no    | 110
Flatbread| 35      | flour      | yes   | 350
```

In `schema.sql`, create three tables with **these** names and columns. The tests insert rows with their own
ids, so use `integer PRIMARY KEY`:

```text
recipes     (id, name, minutes)
ingredients (id, name, vegan)
parts       (recipe_id, ingredient_id, grams)
```

The database must refuse any write that breaks a rule:

1. Every column is required.
2. The name of a recipe is unique, and so is the name of an ingredient.
3. `minutes` and `grams` are greater than 0.
4. A part belongs to an existing recipe and an existing ingredient, and a recipe has each ingredient **once**.
5. Deleting a recipe deletes its parts. An ingredient that a recipe uses cannot be deleted.

Then write `recipe_card.sql`, one query over your tables:

| Columns | Rows and order |
| --- | --- |
| recipe name, number of ingredients, total grams, vegan, speed | every recipe, also one without parts (`0`, `0`, vegan). `vegan` is true when **no** ingredient is not vegan. `speed` ranks the recipes by `minutes`, fastest first; ties share a rank without a gap (1, 1, 2). By speed, then name |

Tools: `PRIMARY KEY (a, b)`, `REFERENCES ... ON DELETE CASCADE`, `CHECK`, `boolean`,
`coalesce(bool_and(vegan), true)`, `dense_rank()`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
