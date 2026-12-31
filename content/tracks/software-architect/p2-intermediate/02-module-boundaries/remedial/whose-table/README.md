# Whose Table Is It?

Practice for *Module Boundaries*. The modules respect each other in Java. Then somebody writes `JOIN customers` in the shipping module, and both are tied together again, at a place that no Java rule can see. Write the missing rule: `TableRules(Map<String, Set<String>> owners)`. It knows for each module the tables that belong to it.

**`Set<String> tables(String sql)`** returns the tables that a statement uses, sorted, in lower case. It is no complete SQL parser. A table is the name after `FROM`, `JOIN`, `INTO` or `UPDATE`, in any case.

- `--` comments and `'texts in quotes'` do not count (a quote inside is written twice: `'it''s'`).
- `FROM a, b` with a comma is not used in this team, but `FROM (SELECT …)` is: a `(` is no table.
- `FROM shop.orders` and `FROM "Orders"` are both the table `orders`.
- `DELETE FROM t`, `INSERT INTO t` and `UPDATE t SET` need nothing special. But `FOR UPDATE` at the end and `ON CONFLICT … DO UPDATE SET` have no table after `UPDATE`.
- `EXTRACT(YEAR FROM placed_at)` is no table either: after `EXTRACT(`, skip the next `FROM`.

**`List<String> violations(List<Query> queries)`** gets queries with their `module` and `sql`. For each table that belongs to **another** module:

```text
shipping uses customers, which belongs to sales
```

Every line once, sorted. A table that nobody owns gives `shipping uses logs, which belongs to nobody`. When two modules own the same table, the constructor throws an `IllegalArgumentException`: a table with two owners has none.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
