CREATE FUNCTION keep_old_title() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO title_history (recipe_id, old_title, new_title) VALUES (NEW.id, OLD.title, NEW.title);
    RETURN NULL;
END
$$;

CREATE TRIGGER recipes_title_history
AFTER UPDATE ON recipes
FOR EACH ROW WHEN (OLD.title IS DISTINCT FROM NEW.title)
EXECUTE FUNCTION keep_old_title();
