SELECT rolname AS role
FROM pg_roles
WHERE NOT rolsuper
  AND rolname NOT LIKE 'pg\_%'
  AND has_column_privilege(rolname, 'customers', 'email', 'SELECT')
ORDER BY rolname
