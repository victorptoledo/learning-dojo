SELECT title, genre
FROM films
WHERE genre = 'comedy' OR minutes <= 90
ORDER BY title;
