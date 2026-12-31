SELECT place, share, cost - share * pupils AS rest
FROM (
    SELECT place, cost, pupils, trunc(cost / pupils, 2) AS share
    FROM trips
    WHERE pupils > 0
) AS shared
ORDER BY place;
