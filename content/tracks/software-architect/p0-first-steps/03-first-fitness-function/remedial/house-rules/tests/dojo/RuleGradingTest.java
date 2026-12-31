package dojo;

import static dojo.Rules.all;
import static dojo.Rules.inPackage;
import static dojo.Rules.named;
import static dojo.Rules.ofKind;
import static dojo.Rules.with;
import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Type.Kind;
import java.util.List;
import java.util.Set;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;

class RuleGradingTest {
    static final List<Type> SHOP = List.of(
            new Type("shop.web", "OrderController", Kind.CLASS, Set.of("Controller")),
            new Type("shop.domain", "Order", Kind.RECORD, Set.of()),
            new Type("shop.domain.price", "IPriceRepository", Kind.INTERFACE, Set.of()),
            new Type("shop.domain", "OrderRepository", Kind.INTERFACE, Set.of()),
            new Type("shop.domainevents", "OrderPlaced", Kind.RECORD, Set.of("Event", "Stable")),
            new Type("shop.domain", "Color", Kind.ENUM, Set.of()));

    static void fits(String expected, Predicate<Type> which) {
        assertEquals(expected, String.join(" ", SHOP.stream().filter(which).map(Type::name).toList()));
    }

    @Test
    void packages_and_what_is_below() {
        fits("Order IPriceRepository OrderRepository Color", inPackage("shop.domain"));
        fits("IPriceRepository", inPackage("shop.domain.price"));
        fits("", inPackage("shop.dom"));
        fits("OrderController Order IPriceRepository OrderRepository OrderPlaced Color", inPackage("shop"));
    }

    @Test
    void patterns() {
        fits("IPriceRepository OrderRepository", named("*Repository"));
        fits("IPriceRepository", named("I*"));
        fits("Order", named("Order"));
        fits("OrderController Order OrderRepository OrderPlaced", named("Order*"));
        fits("OrderController IPriceRepository OrderRepository OrderPlaced Color", named("*o*r*").or(named("*P*d")));
        fits("", named("Orde."));
        fits("", named("[A-Z]*"));
        fits("OrderController Order IPriceRepository OrderRepository OrderPlaced Color", named("*"));
    }

    @Test
    void kinds_and_annotations() {
        fits("IPriceRepository OrderRepository", ofKind(Kind.INTERFACE));
        fits("OrderPlaced", with("Stable"));
        fits("OrderController Order IPriceRepository OrderRepository OrderPlaced Color", all());
    }

    @Test
    void violations_are_sorted() {
        var rule = Rule.of("must be a record", inPackage("shop.domain"), ofKind(Kind.RECORD));
        assertEquals(List.of("shop.domain.Color: must be a record", "shop.domain.OrderRepository: must be a record",
                "shop.domain.price.IPriceRepository: must be a record"), rule.check(SHOP));
        assertEquals(List.of(), Rule.of("x", with("Controller"), inPackage("shop.web").and(named("*Controller"))).check(SHOP));
    }

    @Test
    void a_rule_that_checks_nothing() {
        assertEquals(List.of("rule without types: be good"), Rule.of("be good", inPackage("shop.core"), all()).check(SHOP));
        assertEquals(List.of("rule without types: be good"), Rule.of("be good", all(), all()).check(List.of()));
    }
}
