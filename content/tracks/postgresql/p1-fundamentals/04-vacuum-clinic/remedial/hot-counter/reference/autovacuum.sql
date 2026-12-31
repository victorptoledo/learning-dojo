ALTER TABLE clicks SET (autovacuum_vacuum_threshold = 500, autovacuum_vacuum_scale_factor = 0.02);

ALTER TABLE archive SET (autovacuum_enabled = false);
