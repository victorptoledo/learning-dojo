package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class GlossaryTest {
    @Test
    void sales_has_customers() {
        var glossary = new Glossary(List.of(new Term("sales", "customer", Set.of("client", "user"))));
        assertEquals(List.of("ClientId: in sales, say customer, not client"), glossary.check("sales", List.of("Order", "ClientId")));
    }
}
