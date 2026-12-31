SELECT distance_km / 50 * 50 AS band, count(*) AS trips
FROM trips
GROUP BY band
ORDER BY band;
