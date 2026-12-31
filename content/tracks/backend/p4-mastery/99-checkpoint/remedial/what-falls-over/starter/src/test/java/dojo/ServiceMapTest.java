package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class ServiceMapTest {
    @Test
    void the_shop_needs_the_prices() {
        var map = new ServiceMap(List.of(new Dependency("shop", "prices", true), new Dependency("shop", "tips", false)));
        assertEquals(Set.of("prices", "shop"), map.fails("prices").down());
        assertEquals(Set.of("shop"), map.fails("tips").worse());
    }
}
