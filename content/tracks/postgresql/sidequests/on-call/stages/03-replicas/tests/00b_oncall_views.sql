-- More helpers of the on-call tests (no tests here).

-- Makes a query file of the kata a temporary view, so a test can look at some of its rows.
CREATE FUNCTION oncall_test.as_view(file text, name text) RETURNS void
LANGUAGE plpgsql AS $$
BEGIN
    EXECUTE format('CREATE TEMP VIEW %I AS %s', name, dojo.sql_of(file));
END
$$;
