package dojo;

import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.LocalTime;
import java.util.Set;
import org.junit.jupiter.api.Test;

class OpeningHoursTest {
    @Test
    void a_shop_cannot_close_before_it_opens() {
        assertThrows(IllegalArgumentException.class,
                () -> new ShopProperties(LocalTime.of(18, 0), LocalTime.of(9, 0), Set.of()));
    }
}
