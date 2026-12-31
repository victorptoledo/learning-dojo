CREATE TABLE recipes (
    id      integer PRIMARY KEY,
    name    text NOT NULL UNIQUE,
    minutes integer NOT NULL CHECK (minutes > 0)
);

CREATE TABLE ingredients (
    id    integer PRIMARY KEY,
    name  text NOT NULL UNIQUE,
    vegan boolean NOT NULL
);

CREATE TABLE parts (
    recipe_id     integer NOT NULL REFERENCES recipes (id) ON DELETE CASCADE,
    ingredient_id integer NOT NULL REFERENCES ingredients (id),
    grams         numeric NOT NULL CHECK (grams > 0),
    PRIMARY KEY (recipe_id, ingredient_id)
);
