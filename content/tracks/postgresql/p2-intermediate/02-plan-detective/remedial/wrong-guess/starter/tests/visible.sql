SELECT dojo.query_eq(
    'measures the top node of each plan',
    'top_node.sql',
    $$VALUES (3, 'Hash Join', 2500, 0, 2500.0), (1, 'Seq Scan', 100, 1000, 10.0), (2, 'Sort', 50, 40, 1.3)$$,
    ordered => true
);
