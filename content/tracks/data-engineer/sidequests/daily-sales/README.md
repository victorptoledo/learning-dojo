# Sidequest: Daily sales pipeline

Three bakeries of a small chain send the head office one file a day from their tills. The
files are messy: spaces around values, dates in two formats, prices with a decimal comma,
orders sent twice. The owners want two things every morning: yesterday's numbers, and to know
when a store sent nothing at all.

You build the pipeline from an empty folder, with two tools, the way most data teams do:

1. **Python cleans** (`pipeline.py`, checked on `dojo-python`): each raw file becomes a clean
   `orders.csv` and a `rejects.csv` that says which line was refused and why. This is the
   contract between the two halves: the clean file is the only thing the database reads.
2. **PostgreSQL loads** (`schema.sql` and `load.sql`, checked on `dojo-sql`): a clean file
   goes through a staging table into `sales`, and loading the same day again, or a corrected
   version of it, replaces that day instead of doubling it.
3. **SQL reports** (checked on `dojo-sql`): the daily summary, the product ranking and the
   store-days with no sales.

How it is checked:

- Each stage runs the contract tests of every stage up to it, on the image of each stage: from
  stage 2 on, the Python tests keep running on `dojo-python` while the SQL tests run on
  `dojo-sql`, and both must pass.
- The SQL tests do not run your Python (there is no Python on `dojo-sql`): they bring clean
  files of their own in the format stage 1 defines, and copy them into your staging table.
  Keep the format exact and the two halves fit.
- The file names, columns and exit codes in each stage are the contract. How you structure
  the code and the queries is yours. Use the Python standard library only.
- The `.sql` files hold plain statements: no `BEGIN`/`COMMIT` and no `psql` commands, because
  the dojo runs each file inside its own transaction and rolls it back after every test.
- Try the SQL with `docker run -it --rm --network none -v "${PWD}:/work" dojo-sql play` from
  this folder, then `\i schema.sql` and
  `\copy staging_orders FROM 'out/orders.csv' WITH (FORMAT csv, HEADER true)`.

When you are done, `[A]` copies a review prompt: ask an AI where your pipeline would break
first with real files.
