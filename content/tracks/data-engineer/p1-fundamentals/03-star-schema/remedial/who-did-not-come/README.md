# Who Did Not Come?

Practice for *A Star Schema for Sales*. Not every fact has an amount. "Ada was in the yoga class on Monday" is a fact without any number: a **factless fact table**. You count its rows. And one question is harder than it looks: who did **not** come? No row says that. So there is a second fact table, with what was **planned**. The star of a sports club is done, see `fixture/01_club.sql`:

```text
dim_date (date_key, full_date, weekday)       dim_member (member_key, name, city)
dim_course (course_key, title, trainer)
fact_signup     (date_key, course_key, member_key)   who wanted to come
fact_attendance (date_key, course_key, member_key)   who came, also without a sign-up
```

**`missing.sql`**: everybody who signed up and did not come. The columns are `full_date, title, name`, sorted by these three.

**`courses.sql`**: one row for **each** course, also for one that nobody has ever signed up for, sorted by `title`:

| Column | Meaning |
| --- | --- |
| `title` | the course |
| `signups` | how many sign-ups |
| `came` | how many of **these** came |
| `walk_ins` | how many came without a sign-up |
| `show_rate` | `came` in percent of `signups`, rounded to a whole number. `NULL` without sign-ups |

Careful: when you join both fact tables to the course and count, every sign-up meets every attendance, and all numbers are too large.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
