package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Set;
import org.junit.jupiter.api.Test;

class MovieNightTest {
    @Test
    void a_short_comedy() {
        Wish wish = Wishes.shorterThan(120).and(Wishes.genre("comedy"));
        assertTrue(wish.fits(new Movie("Null Island", 95, Set.of("comedy"))));
        assertEquals("(under 120 min and genre comedy)", wish.text());
    }
}
