CREATE TABLE rides (
    ride_id    integer PRIMARY KEY,
    city       text NOT NULL,
    started_at timestamptz NOT NULL,
    km         numeric(6, 1) NOT NULL,
    deleted    boolean NOT NULL DEFAULT false,
    loaded_at  timestamptz NOT NULL
);
CREATE TABLE daily_rides (day date, city text, rides bigint NOT NULL, km numeric NOT NULL, PRIMARY KEY (day, city));
CREATE TABLE job_state (job text PRIMARY KEY, loaded_until timestamptz NOT NULL);

INSERT INTO rides VALUES
    (1, 'Rome', '2031-05-01 08:00+00', 2.0, false, '2031-05-02 01:00+00'),
    (2, 'Rome', '2031-05-01 09:00+00', 3.0, false, '2031-05-02 01:00+00'),
    (3, 'Oslo', '2031-05-01 09:00+00', 1.0, false, '2031-05-02 01:00+00'),
    (4, 'Rome', '2031-05-02 10:00+00', 4.0, false, '2031-05-03 01:00+00'),
    -- new since the last run: a late one, and one of today
    (5, 'Rome', '2031-05-01 23:30+00', 1.5, false, '2031-05-04 01:00+00'),
    (6, 'Oslo', '2031-05-03 07:00+00', 2.5, false, '2031-05-04 01:00+00');

INSERT INTO daily_rides VALUES
    ('2031-05-01', 'Rome', 2, 5.0),
    ('2031-05-01', 'Oslo', 99, 99.0),  -- corrected by hand: leave it
    ('2031-05-02', 'Rome', 1, 4.0);
INSERT INTO job_state VALUES ('daily_rides', '2031-05-03 01:00+00'), ('other', '2031-01-01 00:00+00');
