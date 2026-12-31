package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.function.Function;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;

class LostAndFoundGradingTest {
    private static Catalog<Integer, String> words(String... words) {
        // A function on Object works on a catalog of strings: ? super V.
        Function<Object, Integer> length = value -> value.toString().length();
        var catalog = new Catalog<Integer, String>(length);
        for (String word : words) {
            catalog.add(word);
        }
        return catalog;
    }

    @Test
    void finds_by_the_computed_key() {
        assertEquals(Optional.of("tea"), words("tea", "milk").find(3));
        assertEquals(Optional.empty(), words("tea").find(9));
    }

    @Test
    void refuses_a_duplicate_key_and_keeps_the_first() {
        var catalog = words("tea");
        var e = assertThrows(IllegalStateException.class, () -> catalog.add("ham"));
        assertEquals("duplicate key 3", e.getMessage());
        assertEquals(Optional.of("tea"), catalog.find(3));
    }

    @Test
    void replaces_only_what_is_there() {
        var catalog = words("tea");
        catalog.replace("ham");
        assertEquals(Optional.of("ham"), catalog.find(3));
        var e = assertThrows(NoSuchElementException.class, () -> catalog.replace("milk"));
        assertEquals("no 4", e.getMessage());
        assertEquals(Optional.empty(), catalog.find(4));
    }

    @Test
    void filters_in_key_order() {
        var catalog = words("sugar", "tea", "coffee", "milk");
        Predicate<Object> hasE = value -> value.toString().contains("e");
        assertEquals(List.of("tea", "coffee"), catalog.where(hasE));
        var all = catalog.where(word -> true);
        assertEquals(List.of("tea", "milk", "sugar", "coffee"), all);
        assertThrows(UnsupportedOperationException.class, () -> all.add("x"));
    }

    @Test
    void a_claim_sets_the_owner() {
        var desk = new LostAndFound();
        desk.report("hat", "hall");
        assertEquals(new Item(1, "hat", "hall", "Ada"), desk.claim(1, "Ada"));
    }

    @Test
    void an_unknown_item_cannot_be_claimed() {
        var e = assertThrows(ClaimException.Unknown.class, () -> new LostAndFound().claim(4, "Ada"));
        assertEquals("there is no item 4", e.getMessage());
    }

    @Test
    void an_item_is_claimed_once() {
        var desk = new LostAndFound();
        desk.report("hat", "hall");
        desk.claim(1, "Ada");
        var e = assertThrows(ClaimException.AlreadyClaimed.class, () -> desk.claim(1, "Alan"));
        assertEquals("item 1 belongs to Ada", e.getMessage());
    }

    @Test
    void groups_what_is_waiting() {
        var desk = new LostAndFound();
        desk.report("umbrella", "platform 2");
        desk.report("scarf", "hall");
        desk.report("hat", "hall");
        desk.report("phone", "cafe");
        desk.claim(4, "Ada");
        assertEquals("{hall=[hat, scarf], platform 2=[umbrella]}", desk.waitingByPlace().toString());
    }
}
