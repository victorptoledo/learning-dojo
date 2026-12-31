package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.LocalDateTime;
import org.junit.jupiter.api.Test;

class RoomTest {
    static Slot slot(int from, int to) {
        return new Slot(LocalDateTime.of(2030, 1, 7, from, 0), LocalDateTime.of(2030, 1, 7, to, 0));
    }

    @Test
    void bob_was_faster() {
        var room = new Room("Blue", 6);
        room.book("bob", 4, slot(10, 12));
        room.book("ada", 2, slot(12, 13));
        assertEquals("taken by bob", assertThrows(Refused.class, () -> room.book("ada", 2, slot(11, 12))).getMessage());
    }
}
