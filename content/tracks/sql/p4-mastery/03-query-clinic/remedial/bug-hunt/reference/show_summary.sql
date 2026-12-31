SELECT s.title,
       (SELECT count(e.sold_at) FROM seats AS e WHERE e.show_id = s.id) AS sold,
       (SELECT round(avg(r.stars), 1) FROM reviews AS r WHERE r.show_id = s.id) AS stars
FROM shows AS s
ORDER BY s.title;
