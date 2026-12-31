package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class AcceptTest {
    @Test
    void the_highest_weight_wins() {
        var offered = List.of("application/json", "text/csv");
        assertEquals(Optional.of("text/csv"), Accept.choose("application/json;q=0.5, text/csv", offered));
        assertEquals(Optional.empty(), Accept.choose("image/png", offered));
    }
}
