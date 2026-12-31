SET LOCAL lock_timeout = '1s';
ALTER TABLE printers ADD COLUMN location text;
