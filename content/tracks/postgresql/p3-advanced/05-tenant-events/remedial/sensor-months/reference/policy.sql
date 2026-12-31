CREATE ROLE grower NOLOGIN;
GRANT SELECT ON readings TO grower;

ALTER TABLE readings ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_readings ON readings FOR SELECT TO grower
    USING (owner_id = nullif(current_setting('app.owner_id', true), '')::integer);
