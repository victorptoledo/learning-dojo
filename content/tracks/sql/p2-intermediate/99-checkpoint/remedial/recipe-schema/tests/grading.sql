-- Valid rows that every schema must accept, inserted after schema.sql.
\set base 'INSERT INTO recipes VALUES (1, ''Pancakes'', 20), (2, ''Flatbread'', 35), (3, ''Water'', 1), (4, ''Omelette'', 20); INSERT INTO ingredients VALUES (1, ''flour'', true), (2, ''egg'', false), (3, ''salt'', true); INSERT INTO parts VALUES (1, 1, 200), (1, 2, 110), (2, 1, 350), (2, 3, 5), (4, 2, 165)'

SELECT dojo.script_ok(
    'accepts valid rows', 'schema.sql',
    $$SELECT (SELECT count(*) FROM parts) = 5$$,
    'the valid rows were not all stored', after => :'base'
);

SELECT dojo.script_fails(
    'refuses a recipe without a name', 'schema.sql',
    $$INSERT INTO recipes VALUES (9, NULL, 10)$$, '23502', 'a recipe needs a name', after => :'base'
);

SELECT dojo.script_fails(
    'refuses an ingredient that may be vegan', 'schema.sql',
    $$INSERT INTO ingredients VALUES (9, 'mystery', NULL)$$, '23502', 'vegan is required', after => :'base'
);

SELECT dojo.script_fails(
    'refuses a part without grams', 'schema.sql',
    $$INSERT INTO parts VALUES (1, 3, NULL)$$, '23502', 'grams are required', after => :'base'
);

SELECT dojo.script_fails(
    'refuses a second recipe with the same name', 'schema.sql',
    $$INSERT INTO recipes VALUES (9, 'Pancakes', 10)$$, '23505', 'recipe names are unique', after => :'base'
);

SELECT dojo.script_fails(
    'refuses a second ingredient with the same name', 'schema.sql',
    $$INSERT INTO ingredients VALUES (9, 'flour', true)$$, '23505', 'ingredient names are unique', after => :'base'
);

SELECT dojo.script_fails(
    'refuses zero grams', 'schema.sql',
    $$INSERT INTO parts VALUES (1, 3, 0)$$, '23514', 'grams must be greater than 0', after => :'base'
);

SELECT dojo.script_fails(
    'refuses the same ingredient twice in a recipe', 'schema.sql',
    $$INSERT INTO parts VALUES (1, 1, 50)$$, '23505', 'a recipe has each ingredient once', after => :'base'
);

SELECT dojo.script_fails(
    'refuses a part of an unknown recipe', 'schema.sql',
    $$INSERT INTO parts VALUES (99, 1, 50)$$, '23503', 'the recipe must exist', after => :'base'
);

SELECT dojo.script_fails(
    'refuses an unknown ingredient', 'schema.sql',
    $$INSERT INTO parts VALUES (3, 99, 50)$$, '23503', 'the ingredient must exist', after => :'base'
);

SELECT dojo.script_fails(
    'keeps an ingredient in use', 'schema.sql',
    $$DELETE FROM ingredients WHERE id = 1$$, '23', 'an ingredient in use cannot be deleted', after => :'base'
);

SELECT dojo.script_eq(
    'deleting a recipe deletes its parts', 'schema.sql',
    $$SELECT recipe_id, ingredient_id FROM parts$$,
    $$VALUES (2, 1), (2, 3), (4, 2)$$,
    after => :'base' || $$; DELETE FROM recipes WHERE id = 1$$
);

SELECT dojo.query_eq(
    'the card of every recipe', 'recipe_card.sql',
    $$VALUES ('Water', 0, 0, true, 1), ('Omelette', 1, 165, false, 2), ('Pancakes', 2, 310, false, 2),
             ('Flatbread', 2, 355, true, 3)$$,
    ordered => true,
    setup => $$SELECT dojo.run_file('schema.sql'); $$ || :'base'
);
