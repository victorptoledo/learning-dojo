ALTER TABLE recipes
    ADD COLUMN doc tsvector GENERATED ALWAYS AS (to_tsvector('english', title || ' ' || steps)) STORED;

CREATE INDEX recipes_doc ON recipes USING gin (doc);
