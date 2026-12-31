CREATE TABLE plan_changes (
    change_id   integer PRIMARY KEY,
    member_id   integer NOT NULL,
    plan        text,
    price_cents integer,
    changed_at  date NOT NULL
);
CREATE TABLE visits (visit_id integer PRIMARY KEY, member_id integer NOT NULL, visited_at date NOT NULL);

INSERT INTO plan_changes VALUES
    (1, 1, 'basic', 1000, '2031-01-01'),
    (2, 1, 'basic', 1000, '2031-02-01'),
    (3, 1, 'pro',   2500, '2031-03-01'),
    (4, 2, 'pro',   2500, '2031-03-01');
INSERT INTO visits VALUES (1, 1, '2031-02-15'), (2, 1, '2031-03-01'), (3, 2, '2031-05-01');
