CREATE TABLE dim_date (date_key integer PRIMARY KEY, full_date date NOT NULL UNIQUE, weekday text NOT NULL);
CREATE TABLE dim_member (member_key integer PRIMARY KEY, name text NOT NULL, city text NOT NULL);
CREATE TABLE dim_course (course_key integer PRIMARY KEY, title text NOT NULL, trainer text NOT NULL);

CREATE TABLE fact_signup (
    date_key   integer REFERENCES dim_date,
    course_key integer REFERENCES dim_course,
    member_key integer REFERENCES dim_member,
    PRIMARY KEY (date_key, course_key, member_key)
);
CREATE TABLE fact_attendance (
    date_key   integer REFERENCES dim_date,
    course_key integer REFERENCES dim_course,
    member_key integer REFERENCES dim_member,
    PRIMARY KEY (date_key, course_key, member_key)
);

INSERT INTO dim_date VALUES (20310505, '2031-05-05', 'Monday'), (20310506, '2031-05-06', 'Tuesday'), (20310512, '2031-05-12', 'Monday');
INSERT INTO dim_member VALUES (1, 'Ada', 'London'), (2, 'Bob', 'Paris'), (3, 'Cleo', 'London'), (4, 'Dan', 'Rome');
INSERT INTO dim_course VALUES (1, 'Yoga', 'Mia'), (2, 'Boxing', 'Tom'), (3, 'Chess', 'Mia'), (4, 'Dance', 'Ida');

INSERT INTO fact_signup VALUES
    (20310505, 1, 1), (20310505, 1, 2), (20310505, 1, 3),
    (20310506, 2, 1), (20310506, 2, 4),
    (20310512, 1, 1), (20310512, 1, 2), (20310512, 1, 4);
INSERT INTO fact_attendance VALUES
    (20310505, 1, 1), (20310505, 1, 3), (20310505, 1, 4),
    (20310506, 2, 1), (20310506, 2, 4), (20310506, 2, 3),
    (20310512, 1, 2), (20310512, 4, 3);
