SELECT title, minutes
FROM films
WHERE NOT seen
ORDER BY minutes, title;
