SELECT sale_date, store,
       count(*)                   AS orders,
       sum(quantity)              AS units,
       sum(quantity * unit_price) AS revenue
FROM sales
GROUP BY sale_date, store
ORDER BY sale_date, store;
