CREATE TABLE readings (
    owner_id integer NOT NULL,
    sensor   text NOT NULL,
    at       timestamptz NOT NULL,
    celsius  numeric NOT NULL,
    PRIMARY KEY (owner_id, sensor, at)
) PARTITION BY RANGE (at);

CREATE TABLE readings_2026_01 PARTITION OF readings
    FOR VALUES FROM ('2026-01-01 00:00+00') TO ('2026-02-01 00:00+00');
CREATE TABLE readings_2026_02 PARTITION OF readings
    FOR VALUES FROM ('2026-02-01 00:00+00') TO ('2026-03-01 00:00+00');
CREATE TABLE readings_rest PARTITION OF readings DEFAULT;
