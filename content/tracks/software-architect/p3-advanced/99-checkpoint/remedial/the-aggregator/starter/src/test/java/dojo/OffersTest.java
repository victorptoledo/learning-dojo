package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class OffersTest {
    @Test
    void the_cheapest_of_two() {
        List<Best> sent = new ArrayList<>();
        var offers = new Offers(Duration.ofSeconds(10), Clock.systemUTC(), sent::add);
        offers.ask("bike", Set.of("north", "south"));
        offers.answer("bike", "south", 30_000);
        assertEquals(List.of(), sent);
        offers.answer("bike", "north", 25_000);
        assertEquals(List.of(new Best("bike", "north", 25_000, 2, 2)), sent);
    }
}
