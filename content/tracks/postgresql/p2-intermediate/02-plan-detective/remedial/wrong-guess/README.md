# Wrong Guess

Practice for *Plan Detective*. `fixture/01_cars.sql` creates:

```text
cars  (id, brand, model, colour)     20 000 rows; a model belongs to exactly one brand
plans (id, plan jsonb)               the output of EXPLAIN (ANALYZE, FORMAT JSON), without the outer array
```

| File | Kind | Task |
| --- | --- | --- |
| `statistics.sql` | statement | `WHERE brand = 'brand 3' AND model = 'model 13'` finds 1000 rows and the planner expects 100, because it multiplies two fractions as if they were independent. Create **extended statistics** that fix this. No index, no change of data |
| `rare_colours.sql` | query | From `pg_stats`, without reading `cars`: the most common colours of `public.cars` that the planner believes to be in **less than 10%** of the rows: `colour`, `percent` (1 decimal), rarest first |
| `top_node.sql` | query | For each saved plan: `id`, the `node_type` of its **top** node, `estimated` and `actual` rows, and `times_off`: the larger number divided by the smaller, 1 decimal, with 0 taken as 1. Worst first, then `id` |

Statistics are collected by `ANALYZE`, which the tests run after your file.

Tools: `CREATE STATISTICS name (dependencies) ON a, b FROM t`,
`unnest(most_common_vals::text::text[], most_common_freqs) AS t(colour, frequency)`,
`plan -> 'Plan' ->> 'Node Type'` (the keys are `"Node Type"`, `"Plan Rows"` and `"Actual Rows"`),
`greatest`, `least`.

In `play`, compare `EXPLAIN SELECT * FROM cars WHERE ...` before and after `\i statistics.sql` and `ANALYZE cars;`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
