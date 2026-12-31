-- Each test runs one of your files and compares its rows with the expected ones.
SELECT dojo.query_eq(
    'lists the genres of the films seen',
    'genres_seen.sql',
    $$VALUES ('comedy'), ('drama')$$,
    ordered => true
);
