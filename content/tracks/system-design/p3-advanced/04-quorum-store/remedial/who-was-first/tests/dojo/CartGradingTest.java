package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Versions.Order;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class CartGradingTest {
    @Test
    void counting_writes() {
        Map<String, Integer> start = Map.of("a", 1);
        assertEquals(Map.of("a", 2), Versions.next(start, "a"));
        assertEquals(Map.of("a", 1, "b", 1), Versions.next(start, "b"));
        assertEquals(Map.of("a", 1), start);
        assertEquals(Map.of("a", 3, "b", 2, "c", 1), Versions.merge(Map.of("a", 3, "b", 1), Map.of("a", 1, "b", 2, "c", 1)));
    }

    @Test
    void who_knew_what() {
        assertEquals(Order.SAME, Versions.compare(Map.of(), Map.of()));
        assertEquals(Order.SAME, Versions.compare(Map.of("a", 1, "b", 0), Map.of("a", 1)));
        assertEquals(Order.BEFORE, Versions.compare(Map.of("a", 1), Map.of("a", 2)));
        assertEquals(Order.BEFORE, Versions.compare(Map.of("a", 1), Map.of("a", 1, "b", 1)));
        assertEquals(Order.AFTER, Versions.compare(Map.of("a", 2, "b", 1), Map.of("a", 2)));
        assertEquals(Order.CONFLICT, Versions.compare(Map.of("a", 1), Map.of("b", 1)));
        assertEquals(Order.CONFLICT, Versions.compare(Map.of("a", 2, "b", 1), Map.of("a", 1, "b", 5)));
    }

    @Test
    void a_later_write_replaces_the_earlier_one() {
        Cart first = Cart.empty().put("a", Set.of("socks", "hat"));
        Cart second = first.put("b", Set.of("hat"));
        assertEquals(Set.of("hat"), first.sync(second).items(), "the socks were removed on purpose");
        assertEquals(second, second.sync(first));
        assertEquals(second, second.sync(second));
        assertEquals(first, Cart.empty().sync(first));
    }

    @Test
    void a_conflict_keeps_both_in_the_same_order() {
        Cart start = Cart.empty().put("a", Set.of("x"));
        Cart left = start.put("a", Set.of("z"));
        Cart right = start.put("b", Set.of("y"));
        Cart both = left.sync(right);
        assertEquals(both, right.sync(left));
        assertEquals(List.of(Set.of("y"), Set.of("z")), both.versions().stream().map(Cart.Version::items).toList());
        assertEquals(Set.of("y", "z"), both.items());
    }

    @Test
    void the_next_write_ends_the_conflict() {
        Cart start = Cart.empty().put("a", Set.of("x"));
        Cart both = start.put("a", Set.of("z")).sync(start.put("b", Set.of("y")));
        Cart solved = both.put("b", Set.of("z"));
        assertEquals(List.of(new Cart.Version(Map.of("a", 2, "b", 2), Set.of("z"))), solved.versions());
        assertEquals(solved, both.sync(solved));
    }

    @Test
    void three_servers_in_any_order() {
        Cart a = Cart.empty().put("a", Set.of("1"));
        Cart b = Cart.empty().put("b", Set.of("2"));
        Cart c = a.sync(b).put("c", Set.of("1", "2", "3"));
        Cart d = b.put("b", Set.of("4"));
        Cart expected = c.sync(d);
        assertEquals(2, expected.versions().size());
        for (Cart one : List.of(a.sync(b).sync(c).sync(d), d.sync(c).sync(b).sync(a), c.sync(a).sync(d.sync(b)))) {
            assertEquals(expected, one);
        }
        assertEquals(Set.of("1", "2", "3", "4"), expected.items());
    }
}
