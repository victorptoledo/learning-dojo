package dojo;

import static dojo.Rules.inPackage;
import static dojo.Rules.named;
import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class RuleTest {
    @Test
    void no_dtos_in_the_domain() {
        var types = List.of(new Type("shop.domain", "Order", Type.Kind.CLASS, Set.of()), new Type("shop.domain", "OrderDto", Type.Kind.RECORD, Set.of()));
        var rule = Rule.of("no DTOs in the domain", inPackage("shop.domain"), named("*Dto").negate());
        assertEquals(List.of("shop.domain.OrderDto: no DTOs in the domain"), rule.check(types));
    }
}
