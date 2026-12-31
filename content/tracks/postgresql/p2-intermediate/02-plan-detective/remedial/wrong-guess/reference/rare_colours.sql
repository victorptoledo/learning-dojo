SELECT t.colour, round(100 * t.frequency::numeric, 1) AS percent
FROM pg_stats AS s
CROSS JOIN LATERAL unnest(s.most_common_vals::text::text[], s.most_common_freqs) AS t (colour, frequency)
WHERE s.schemaname = 'public'
  AND s.tablename = 'cars'
  AND s.attname = 'colour'
  AND t.frequency < 0.1
ORDER BY percent, colour;
