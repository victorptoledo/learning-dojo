SELECT r.name,
       count(p.ingredient_id) AS ingredients,
       coalesce(sum(p.grams), 0) AS grams,
       coalesce(bool_and(i.vegan), true) AS vegan,
       dense_rank() OVER (ORDER BY r.minutes) AS speed
FROM recipes AS r
LEFT JOIN parts AS p ON p.recipe_id = r.id
LEFT JOIN ingredients AS i ON i.id = p.ingredient_id
GROUP BY r.id, r.name, r.minutes
ORDER BY speed, r.name;
