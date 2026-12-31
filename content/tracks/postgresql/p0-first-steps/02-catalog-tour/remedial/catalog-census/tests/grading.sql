SELECT dojo.query_eq(
    'a table of the same name in another schema does not count',
    'no_primary_key.sql',
    $$VALUES ('import_lines'::name), ('marks')$$,
    ordered => true,
    setup => $$CREATE TABLE public.marks (id integer PRIMARY KEY); CREATE TABLE public.loose (id integer);
               CREATE VIEW school.names AS SELECT name FROM school.pupils$$
);

SELECT dojo.query_eq(
    'a table that gets a key leaves the list',
    'no_primary_key.sql',
    $$VALUES ('import_lines'::name)$$,
    ordered => true,
    setup => $$ALTER TABLE school.marks ADD COLUMN id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY$$
);

SELECT dojo.query_eq(
    'counts live columns only',
    'column_count.sql',
    $$VALUES ('marks'::name, 4), ('pupils', 3), ('rooms', 2), ('import_lines', 1)$$,
    ordered => true
);

SELECT dojo.query_eq(
    'a new column counts and a dropped one does not',
    'column_count.sql',
    $$VALUES ('rooms'::name, 5), ('marks', 3), ('pupils', 3), ('import_lines', 1)$$,
    ordered => true,
    setup => $$ALTER TABLE school.rooms ADD a integer, ADD b integer, ADD c integer; ALTER TABLE school.marks DROP mark$$
);

SELECT dojo.query_eq(
    'the big indexes with their size',
    'big_indexes.sql',
    $$VALUES ('marks_pupil'::name, 'marks'::name, pg_relation_size('school.marks_pupil')),
             ('marks_day', 'marks', pg_relation_size('school.marks_day'))$$,
    ordered => true
);

SELECT dojo.query_eq(
    'leaves out other schemas and big tables',
    'big_indexes.sql',
    $$VALUES ('marks_day'::name, 'marks'::name, pg_relation_size('school.marks_day'))$$,
    ordered => true,
    setup => $$DROP INDEX school.marks_pupil; CREATE TABLE public.big AS SELECT i FROM generate_series(1, 20000) AS i;
               CREATE INDEX big_i ON public.big (i)$$
);
