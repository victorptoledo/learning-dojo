CREATE DOMAIN borrower_name AS text CHECK (trim(VALUE) <> '');
ALTER TABLE loans ALTER COLUMN borrower TYPE borrower_name;

CREATE EXTENSION IF NOT EXISTS btree_gist;
ALTER TABLE loans ADD CONSTRAINT one_loan_at_a_time EXCLUDE USING gist (item_id WITH =, period WITH &&);
