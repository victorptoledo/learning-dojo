package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Location.Kind;
import java.util.List;
import org.junit.jupiter.api.Test;

class LocationsTest {
    @Test
    void a_regular_expression_beats_a_prefix() {
        var locations = new Locations(List.of(new Location(Kind.PREFIX, "/", "app"), new Location(Kind.REGEX, "\\.php$", "php")));
        assertEquals("php", locations.target("/old/page.php?id=1").orElseThrow());
        assertEquals("app", locations.target("/shop").orElseThrow());
    }
}
