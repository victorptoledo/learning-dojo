SELECT place,
       ceil(pupils / 40.0)::integer AS buses,
       ceil(pupils / 40.0)::integer * 40 - pupils AS empty_seats
FROM trips
ORDER BY place;
