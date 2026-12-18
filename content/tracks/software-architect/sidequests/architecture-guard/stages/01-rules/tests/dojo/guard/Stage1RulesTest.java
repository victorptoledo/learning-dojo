package dojo.guard;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class Stage1RulesTest {

    static Dependency d(String from, String to) {
        return new Dependency(from, to);
    }

    static final List<Dependency> DEPS = List.of(
            d("shop.domain.Order", "shop.domain.Money"),
            d("shop.domain.Order", "java.util.List"),
            d("shop.domain.Order", "shop.adapters.db.OrderTable"),
            d("shop.domain.pricing.Discount", "shop.adapters.http.Client"),
            d("shop.domain.Order", "shop.adapters.db.OrderTable"),
            d("shop.app.PlaceOrder", "shop.domain.Order"),
            d("shop.app.PlaceOrder", "shop.adapters.http.Client"),
            d("shop.adapters.db.OrderTable", "shop.domain.Order"),
            d("shop.domainx.Other", "shop.adapters.db.OrderTable"));

    static final List<Rule> RULES = List.of(
            Rule.forbid("domain-free-of-adapters", "shop.domain..", "shop.adapters.."),
            Rule.only("app-uses-domain", "shop.app..", "shop.domain..", "java.."));

    @Test
    void patterns() {
        assertTrue(Fitness.matches("shop.domain..", "shop.domain.Order"));
        assertTrue(Fitness.matches("shop.domain..", "shop.domain.model.Id"));
        assertFalse(Fitness.matches("shop.domain..", "shop.domainx.Other"));
        assertFalse(Fitness.matches("shop.domain..", "shop.Domain"));
        assertTrue(Fitness.matches("shop.app.PlaceOrder", "shop.app.PlaceOrder"));
        assertFalse(Fitness.matches("shop.app.PlaceOrder", "shop.app.PlaceOrderTest"));
    }

    @Test
    void violationsByRuleThenClass() {
        assertEquals(List.of(
                new Violation("domain-free-of-adapters", "shop.domain.Order", "shop.adapters.db.OrderTable"),
                new Violation("domain-free-of-adapters", "shop.domain.pricing.Discount", "shop.adapters.http.Client"),
                new Violation("app-uses-domain", "shop.app.PlaceOrder", "shop.adapters.http.Client")), Fitness.check(DEPS, RULES));
    }

    @Test
    void aCleanCodebasePasses() {
        assertEquals(List.of(), Fitness.check(List.of(d("shop.app.A", "shop.app.B"), d("shop.app.A", "java.time.Clock")), RULES));
    }

    @Test
    void theRatchetToleratesKnownDebtButNotNewDebt() {
        List<Violation> today = Fitness.check(DEPS, RULES);
        Set<String> baseline = Set.of(
                "domain-free-of-adapters: shop.domain.Order -> shop.adapters.db.OrderTable",
                "domain-free-of-adapters: shop.domain.pricing.Discount -> shop.adapters.http.Client",
                "app-uses-domain: shop.app.PlaceOrder -> shop.adapters.http.Client",
                "app-uses-domain: shop.app.Old -> shop.adapters.db.OrderTable");
        Fitness.Verdict ok = Fitness.ratchet(baseline, today);
        assertTrue(ok.pass());
        assertEquals(List.of(), ok.added());
        assertEquals(List.of("app-uses-domain: shop.app.Old -> shop.adapters.db.OrderTable"), ok.fixed());
        assertEquals(3, ok.baseline().size());

        List<Violation> worse = new java.util.ArrayList<>(today);
        worse.add(new Violation("app-uses-domain", "shop.app.Refund", "shop.adapters.db.OrderTable"));
        Fitness.Verdict bad = Fitness.ratchet(ok.baseline(), worse);
        assertFalse(bad.pass());
        assertEquals(List.of("app-uses-domain: shop.app.Refund -> shop.adapters.db.OrderTable"), bad.added());
        assertFalse(bad.baseline().contains("app-uses-domain: shop.app.Refund -> shop.adapters.db.OrderTable"));
    }
}
