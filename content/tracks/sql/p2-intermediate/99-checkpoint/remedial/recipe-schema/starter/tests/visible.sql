SELECT dojo.script_fails(
    'refuses a recipe that takes no time', 'schema.sql',
    $$INSERT INTO recipes VALUES (1, 'Magic', 0)$$, '23514',
    'minutes must be greater than 0'
);
