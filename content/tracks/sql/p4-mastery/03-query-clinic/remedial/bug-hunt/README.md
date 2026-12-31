# Bug Hunt

Practice for *Query Clinic*. The tables are in `fixture/01_shows.sql`:

```text
shows   (id, title, opens_on date, replaced_by → shows; NULL for most of them)
seats   (show_id → shows, seat, sold_at timestamptz; NULL while it is free)
reviews (show_id → shows, stars)
```

Each query below runs without an error and is wrong. Write the cure, with the same columns in the same
order.

**1. `not_a_replacement.sql`**: the shows that replaced no other show. It returns nothing.

```sql
SELECT title FROM shows WHERE id NOT IN (SELECT replaced_by FROM shows) ORDER BY title;
```

**2. `show_summary.sql`**: every show with its sold seats and its average stars (one decimal, NULL without
reviews). The number of seats is too high, and shows without reviews are missing.

```sql
SELECT s.title, count(e.sold_at) AS sold, round(avg(r.stars), 1) AS stars
FROM shows s
JOIN seats e ON e.show_id = s.id
JOIN reviews r ON r.show_id = s.id
GROUP BY s.title
ORDER BY s.title;
```

**3. `november_sales.sql`**: the seats sold in November 2026, in UTC. Most of the last day is missing.

```sql
SELECT count(*) FROM seats WHERE sold_at BETWEEN '2026-11-01' AND '2026-11-30';
```

> [!TIP]
> `x NOT IN (1, NULL)` is never true, because `x <> NULL` is unknown. Two joins to two "many" sides multiply
> their rows: aggregate each side on its own first. A month ends before the first instant of the next one.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
