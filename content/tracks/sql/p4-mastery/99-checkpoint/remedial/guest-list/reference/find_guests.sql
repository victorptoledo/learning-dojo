CREATE OR REPLACE FUNCTION find_guests(term text) RETURNS TABLE (id integer, name text)
LANGUAGE sql STABLE AS $$
    SELECT g.id, g.name
    FROM guests AS g
    WHERE strpos(lower(g.name), lower(term)) > 0
    ORDER BY g.id
$$;
