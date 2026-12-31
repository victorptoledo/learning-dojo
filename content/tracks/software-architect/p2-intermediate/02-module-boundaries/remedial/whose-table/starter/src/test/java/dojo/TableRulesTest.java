package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class TableRulesTest {
    @Test
    void shipping_reads_the_customers() {
        var rules = new TableRules(Map.of("sales", Set.of("customers"), "shipping", Set.of("parcels")));
        var query = new Query("shipping", "SELECT * FROM parcels p JOIN customers c ON c.id = p.customer_id");
        assertEquals(List.of("shipping uses customers, which belongs to sales"), rules.violations(List.of(query)));
    }
}
