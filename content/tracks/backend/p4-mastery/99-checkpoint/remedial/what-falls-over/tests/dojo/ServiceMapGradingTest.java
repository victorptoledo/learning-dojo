package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class ServiceMapGradingTest {
    /** "a>b" is hard, "a-b" is soft. */
    static ServiceMap map(String arrows) {
        return new ServiceMap(Stream.of(arrows.split(" ")).map(a -> new Dependency(a.substring(0, 1), a.substring(2), a.charAt(1) == '>')).toList());
    }

    static void fails(String arrows, String service, String down, String worse) {
        var effect = map(arrows).fails(service);
        assertEquals(down + " | " + worse, String.join("", effect.down()) + " | " + String.join("", effect.worse()));
    }

    @Test
    void hard_goes_on_and_soft_stops() {
        fails("a>b b>c d>a e-b f>e g-c", "c", "abcd", "eg");
        fails("a>b b>c d>a e-b f>e g-c", "e", "ef", "");
        fails("a>b b>c d>a e-b f>e g-c", "a", "ad", "");
    }

    @Test
    void two_ways_and_circles() {
        fails("a>b a-b", "b", "ab", "");
        fails("a>b b>a c-a", "a", "ab", "c");
        fails("a>x b>x c>a c-b", "x", "abcx", "");
    }

    @Test
    void where_a_second_copy_helps_most() {
        var map = map("a>d b>d c>b e-d");
        assertEquals(List.of("d", "b", "a", "c", "e"), map.mostDangerous(9));
        assertEquals(List.of("d", "b"), map.mostDangerous(2));
    }

    @Test
    void what_a_service_can_promise() {
        var map = map("a>b a>c b>d c>d a-e");
        var own = Map.of("a", 0.9, "b", 0.8, "c", 0.5, "d", 0.1, "e", 0.0);
        assertEquals(0.9 * 0.8 * 0.5 * 0.1, map.availability("a", own), 1e-12);
        assertEquals(0.1, map.availability("d", own), 1e-12);
        assertEquals(0.5 * 0.5, map("a>b b>a").availability("a", Map.of("a", 0.5, "b", 0.5)), 1e-12);
    }

    @Test
    void who_starts_first() {
        assertEquals("cbda", String.join("", map("a>b b>c a>d").startOrder().orElseThrow()));
        assertEquals("abc", String.join("", map("c>a b-c").startOrder().orElseThrow()));
        assertEquals("ab", String.join("", map("a-b b>a").startOrder().orElseThrow()));
        assertEquals(true, map("a>b b>c c>a d>e").startOrder().isEmpty());
        assertEquals(true, new ServiceMap(List.of()).startOrder().orElseThrow().isEmpty());
    }

    @Test
    void unknown_services() {
        assertThrows(IllegalArgumentException.class, () -> map("a>b").fails("z"));
        assertThrows(IllegalArgumentException.class, () -> map("a>b").availability("z", Map.of()));
    }
}
