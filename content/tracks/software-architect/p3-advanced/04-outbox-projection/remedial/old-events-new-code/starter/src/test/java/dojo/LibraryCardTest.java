package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class LibraryCardTest {
    @Test
    void an_event_from_the_old_days() {
        var events = List.of(new Raw("CardOpened", 1, Map.of("name", "Grace Hopper")), new Raw("BookBorrowed", 1, Map.of("title", "Emma")));
        assertEquals("Card[name=Grace Hopper, borrowed=[Emma], feeCents=0, version=2]", LibraryCard.replay(events, LibraryCard.upcasters()).toString());
    }
}
