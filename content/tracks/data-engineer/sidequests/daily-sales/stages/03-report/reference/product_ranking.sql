SELECT product,
       sum(quantity)              AS units,
       sum(quantity * unit_price) AS revenue,
       round(100 * sum(quantity * unit_price)
             / (SELECT sum(quantity * unit_price) FROM sales), 1) AS share
FROM sales
GROUP BY product
ORDER BY revenue DESC, product;
