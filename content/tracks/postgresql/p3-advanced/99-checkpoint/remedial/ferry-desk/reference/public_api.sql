CREATE ROLE web NOLOGIN;

CREATE FUNCTION has_pass(p_email text, p_line text) RETURNS boolean
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
    SELECT EXISTS (
        SELECT 1
        FROM public.passes AS p
        WHERE lower(p.email) = lower(p_email) AND p.line = p_line AND p.active
    )
$$;

REVOKE EXECUTE ON FUNCTION has_pass(text, text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION has_pass(text, text) TO web;
