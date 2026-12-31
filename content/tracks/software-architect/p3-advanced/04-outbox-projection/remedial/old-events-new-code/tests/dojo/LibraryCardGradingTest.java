package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class LibraryCardGradingTest {
    static Raw raw(String type, int version, String... data) {
        Map<String, String> map = new HashMap<>();
        for (int i = 0; i < data.length; i += 2) {
            map.put(data[i], data[i + 1]);
        }
        return new Raw(type, version, map);
    }

    @Test
    void step_by_step() {
        var upcasters = new Upcasters().add("A", 2, d -> Map.of("x", d.get("x") + "2")).add("A", 1, d -> Map.of("x", d.get("x") + "1")).add("B", 1, d -> d);
        assertEquals(raw("A", 3, "x", "-12"), upcasters.upcast(raw("A", 1, "x", "-")));
        assertEquals(raw("A", 3, "x", "-2"), upcasters.upcast(raw("A", 2, "x", "-")));
        assertEquals(raw("A", 3, "x", "-"), upcasters.upcast(raw("A", 3, "x", "-")));
        assertEquals(raw("B", 2), upcasters.upcast(raw("B", 1)));
        assertEquals(raw("C", 1, "y", "z"), upcasters.upcast(raw("C", 1, "y", "z")));
    }

    @Test
    void better_stop_than_guess() {
        var upcasters = new Upcasters().add("A", 1, d -> d).add("A", 3, d -> d);
        assertThrows(IllegalStateException.class, () -> upcasters.upcast(raw("A", 5)));
        assertThrows(IllegalStateException.class, () -> upcasters.upcast(raw("C", 2)));
        assertThrows(IllegalStateException.class, () -> upcasters.upcast(raw("A", 1)));
        assertEquals(4, upcasters.upcast(raw("A", 3)).version());
        assertThrows(IllegalArgumentException.class, () -> upcasters.add("A", 3, d -> d));
    }

    @Test
    void the_old_event_stays() {
        Raw old = raw("CardOpened", 1, "name", "Ada Lovelace");
        Raw fixed = new Raw("CardOpened", 1, Map.of("name", "Ada Lovelace"));
        assertEquals(raw("CardOpened", 2, "firstName", "Ada", "lastName", "Lovelace"), LibraryCard.upcasters().upcast(old));
        assertEquals(raw("CardOpened", 1, "name", "Ada Lovelace"), old);
        assertEquals(2, LibraryCard.upcasters().upcast(fixed).data().size());
    }

    @Test
    void the_history_of_the_library() {
        var upcasters = LibraryCard.upcasters();
        assertEquals(raw("BookReturned", 3, "title", "Emma", "feeCents", "0"), upcasters.upcast(raw("BookReturned", 1, "title", "Emma")));
        assertEquals(raw("BookReturned", 3, "title", "Emma", "feeCents", "300"), upcasters.upcast(raw("BookReturned", 2, "title", "Emma", "fee", "3")));
        assertEquals(raw("CardOpened", 2, "firstName", "", "lastName", "Voltaire"), upcasters.upcast(raw("CardOpened", 1, "name", "Voltaire")));
        assertEquals(raw("CardOpened", 2, "firstName", "Ada King", "lastName", "Lovelace"), upcasters.upcast(raw("CardOpened", 1, "name", "Ada King Lovelace")));
    }

    @Test
    void a_card_with_events_of_all_ages() {
        var events = List.of(raw("CardOpened", 1, "name", "Voltaire"), raw("BookBorrowed", 1, "title", "Emma"), raw("BookBorrowed", 1, "title", "Dune"),
                raw("BookReturned", 1, "title", "Emma"), raw("DoorOpened", 1), raw("BookBorrowed", 1, "title", "Ulysses"), raw("BookReturned", 2, "title", "Dune", "fee", "2"),
                raw("BookBorrowed", 1, "title", "Emma"), raw("BookReturned", 3, "title", "nothing", "feeCents", "50"));
        assertEquals("Card[name=Voltaire, borrowed=[Emma, Ulysses], feeCents=250, version=9]", LibraryCard.replay(events, LibraryCard.upcasters()).toString());
        assertEquals("Card[name=, borrowed=[], feeCents=0, version=0]", LibraryCard.replay(List.of(), LibraryCard.upcasters()).toString());
        assertThrows(IllegalStateException.class, () -> LibraryCard.replay(List.of(raw("BookBorrowed", 2)), LibraryCard.upcasters()));
    }
}
