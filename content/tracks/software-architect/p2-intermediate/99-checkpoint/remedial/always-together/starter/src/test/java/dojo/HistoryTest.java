package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class HistoryTest {
    @Test
    void the_cart_never_changes_alone() {
        var history = new History(List.of(Set.of("cart", "prices"), Set.of("prices"), Set.of("cart", "prices")), 10);
        assertEquals(2, history.together("cart", "prices"));
        assertEquals(1.0, history.coupling("prices", "cart"));
    }
}
