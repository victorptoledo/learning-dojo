CREATE ROLE catalogue NOLOGIN;
GRANT SELECT ON books TO catalogue;

CREATE ROLE desk NOLOGIN;
GRANT catalogue TO desk;
GRANT SELECT (id, name) ON readers TO desk;
GRANT UPDATE (shelf) ON books TO desk;

REVOKE DELETE ON books FROM volunteer;
GRANT desk TO volunteer;

REVOKE SELECT ON readers FROM PUBLIC;
