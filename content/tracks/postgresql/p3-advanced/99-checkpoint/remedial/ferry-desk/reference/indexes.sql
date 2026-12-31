CREATE UNIQUE INDEX passes_one_active ON passes (lower(email), line) WHERE active;

CREATE INDEX closures_period ON closures USING gist (period);
