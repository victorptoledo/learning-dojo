package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Set;
import org.junit.jupiter.api.Test;

class CartTest {
    @Test
    void both_changes_survive() {
        Cart start = Cart.empty().put("a", Set.of("socks"));
        Cart left = start.put("a", Set.of("socks", "hat"));
        Cart right = start.put("b", Set.of("socks", "tea"));
        assertEquals(Set.of("socks", "hat", "tea"), left.sync(right).items());
    }
}
