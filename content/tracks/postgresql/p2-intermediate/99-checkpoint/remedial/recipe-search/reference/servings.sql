CREATE FUNCTION servings_of(p_id integer) RETURNS integer LANGUAGE plpgsql STABLE AS $$
DECLARE
    result integer;
BEGIN
    SELECT (info ->> 'servings')::integer INTO STRICT result FROM recipes WHERE id = p_id;
    RETURN result;
END
$$;
