package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class TwoChoicesTest {
    @Test
    void the_emptier_one_of_two() {
        // The picks are always the servers a and b.
        var balancer = new TwoChoices(List.of("a", "b", "c"), n -> 0);
        assertEquals("a", balancer.open().orElseThrow());
        assertEquals("b", balancer.open().orElseThrow());
        assertEquals("a", balancer.open().orElseThrow());
    }
}
