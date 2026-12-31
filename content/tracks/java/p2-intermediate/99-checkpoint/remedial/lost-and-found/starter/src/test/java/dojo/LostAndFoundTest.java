package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class LostAndFoundTest {
    @Test
    void an_item_gets_the_next_id() {
        var desk = new LostAndFound();
        assertEquals(new Item(1, "umbrella", "platform 2", null), desk.report("umbrella", "platform 2"));
        assertEquals(2, desk.report("hat", "hall").id());
    }
}
