-- The tests load this file into a fresh PostgreSQL 19.
CREATE TABLE recipes (
    id    integer PRIMARY KEY,
    title text NOT NULL,
    steps text NOT NULL,
    info  jsonb NOT NULL
);

CREATE TABLE title_history (
    recipe_id integer NOT NULL,
    old_title text NOT NULL,
    new_title text NOT NULL
);

INSERT INTO recipes VALUES
    (1, 'Apple crumble', 'Bake for 40 minutes.', '{"servings": 6, "diet": ["vegan", "nut-free"]}'),
    (2, 'Apple pie', 'Bake until golden.', '{"servings": 8, "diet": []}'),
    (3, 'Pancakes', 'Fry in a pan.', '{"servings": 4, "diet": ["vegan"]}'),
    (4, 'Oven fruit', 'Slice the apples. Keep baking them slowly.', '{"servings": 2, "diet": ["vegan"]}');
