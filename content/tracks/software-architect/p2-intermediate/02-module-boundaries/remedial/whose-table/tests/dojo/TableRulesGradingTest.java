package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class TableRulesGradingTest {
    static void tables(String expected, String sql) {
        assertEquals(expected, String.join(" ", List.copyOf(TableRules.tables(sql))), sql);
    }

    @Test
    void every_kind_of_statement() {
        tables("orders", "select * from Orders where id = ?");
        tables("a b c", "SELECT 1 FROM c\n  LEFT JOIN b ON true\n  JOIN\ta USING (id)");
        tables("orders", "INSERT INTO orders (id) VALUES (1)");
        tables("orders stock", "UPDATE stock SET n = n - 1 WHERE id IN (SELECT id FROM orders)");
        tables("orders", "DELETE FROM orders");
        tables("", "SELECT 1");
    }

    @Test
    void subqueries_are_no_tables() {
        tables("lines", "SELECT * FROM (SELECT * FROM lines) AS x");
        tables("lines orders", "SELECT * FROM orders o JOIN ( SELECT id FROM lines ) l ON l.id = o.id");
    }

    @Test
    void names_with_schema_or_quotes() {
        tables("orders", "SELECT * FROM shop.orders");
        tables("order lines", "SELECT * FROM \"Shop\" . \"Order Lines\"");
    }

    @Test
    void texts_and_comments() {
        tables("notes", "SELECT 'from customers' FROM notes -- join customers\nWHERE t = 'it''s from customers'");
        tables("notes", "SELECT * FROM notes WHERE a = 'x' -- it's from b");
    }

    @Test
    void words_that_only_look_like_it() {
        tables("orders", "SELECT id FROM orders FOR UPDATE SKIP LOCKED");
        tables("orders", "INSERT INTO orders VALUES (1) ON CONFLICT (id) DO UPDATE SET n = 2");
        tables("orders", "SELECT EXTRACT(YEAR FROM placed_at) FROM orders");
        tables("orders", "SELECT extract ( day\nfrom placed_at), valid_from x FROM orders");
        tables("t", "SELECT updated_from, joined, intoxicated FROM t");
    }

    @Test
    void each_line_once_and_sorted() {
        var rules = new TableRules(Map.of("sales", Set.of("Orders", "customers"), "shipping", Set.of("parcels")));
        assertEquals(List.of("sales uses parcels, which belongs to shipping", "shipping uses customers, which belongs to sales",
                "shipping uses logs, which belongs to nobody"),
                rules.violations(List.of(new Query("shipping", "INSERT INTO logs SELECT * FROM customers"), new Query("sales", "SELECT * FROM orders"),
                        new Query("shipping", "SELECT * FROM parcels JOIN CUSTOMERS ON true"), new Query("sales", "DELETE FROM parcels"))));
        assertEquals(List.of(), rules.violations(List.of()));
    }

    @Test
    void two_owners() {
        assertThrows(IllegalArgumentException.class, () -> new TableRules(Map.of("a", Set.of("t"), "b", Set.of("T"))));
    }
}
