CREATE TABLE crossings (
    line       text NOT NULL,
    departs_at timestamptz NOT NULL,
    seats      integer NOT NULL,
    PRIMARY KEY (line, departs_at)
) PARTITION BY LIST (line);

CREATE TABLE crossings_north PARTITION OF crossings FOR VALUES IN ('north');
CREATE TABLE crossings_south PARTITION OF crossings FOR VALUES IN ('south', 'island');
