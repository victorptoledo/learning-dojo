# Only the Changed Days

Practice for *An Idempotent Incremental Load*. That load kept one row for each order. A **sum** is harder. The table `daily_rides` has the number of rides and the kilometres of each day and city. Some scooters are offline for days, so rides arrive late. Adding new rides to the old sum works until something runs twice. Calculate the **touched days** again, completely, from the source.

```text
rides       (ride_id, city, started_at timestamptz, km numeric, deleted boolean, loaded_at timestamptz)
daily_rides (day date, city text, rides bigint, km numeric, PRIMARY KEY (day, city))
job_state   (job text PRIMARY KEY, loaded_until timestamptz)
```

Write **`refresh.sql`** (it can have several statements, and it runs in one transaction):

1. New rows are those with `loaded_at` **after** `loaded_until` of the job `daily_rides`.
2. For each day **and** city of a new row, calculate the row in `daily_rides` again from **all** its rides. The day is the day in **UTC**.
3. A corrected ride comes as an update of its row in `rides`, with a new `loaded_at`. When it is `deleted`, it does not count. When a day and city have no ride left, their row in `daily_rides` **disappears**. (A ride never changes its day or city.)
4. Then set `loaded_until` to the newest `loaded_at`. Without new rows it stays.

Leave all other days alone: do not even write the same values again. Somebody has corrected the row of a very old day by hand, and the tests look at it. Running the job twice changes nothing.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
