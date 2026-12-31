package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.LocalDateTime;
import java.util.List;
import java.util.NoSuchElementException;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.function.Executable;

class RoomGradingTest {
    final Room room = new Room("Blue", 6);

    static LocalDateTime at(String time) {
        return LocalDateTime.parse("2030-01-07T" + time);
    }

    static Slot slot(String from, String to) {
        return new Slot(at(from), at(to));
    }

    void refused(String reason, Executable action) {
        List<Booking> before = room.bookings();
        room.takeEvents();
        assertEquals(reason, assertThrows(Refused.class, action).getMessage());
        assertEquals(before, room.bookings());
        assertEquals(List.of(), room.takeEvents());
    }

    @Test
    void good_and_bad_slots() {
        slot("10:15", "10:30");
        for (String[] bad : new String[][] {{"10:00", "10:00"}, {"11:00", "10:00"}, {"10:05", "11:00"}, {"10:00", "10:50"}, {"10:00:01", "11:00"}, {"10:00", "11:00:00.5"}}) {
            assertThrows(IllegalArgumentException.class, () -> slot(bad[0], bad[1]), bad[0] + " " + bad[1]);
        }
    }

    @Test
    void overlapping() {
        Slot ten = slot("10:00", "11:00");
        for (Slot other : List.of(ten, slot("10:15", "10:30"), slot("09:00", "12:00"), slot("09:00", "10:15"), slot("10:45", "12:00"))) {
            assertEquals(true, ten.overlaps(other) && other.overlaps(ten), "" + other);
        }
        for (Slot other : List.of(slot("11:00", "12:00"), slot("09:00", "10:00"), slot("12:00", "13:00"))) {
            assertEquals(false, ten.overlaps(other) || other.overlaps(ten), "" + other);
        }
    }

    @Test
    void why_the_room_refuses() {
        String id = room.book("bob", 6, slot("10:00", "11:00"));
        room.book("eve", 1, slot("09:00", "09:30"));
        refused("room has 6 seats", () -> room.book("ada", 7, slot("10:00", "11:00")));
        refused("taken by eve", () -> room.book("ada", 2, slot("09:00", "11:00")));
        refused("only bob can change this booking", () -> room.move(id, "eve", slot("09:00", "10:00")));
        refused("only bob can change this booking", () -> room.cancel(id, "eve"));
        refused("taken by eve", () -> room.move(id, "bob", slot("09:15", "10:15")));
        assertThrows(IllegalArgumentException.class, () -> room.book("ada", 0, slot("20:00", "21:00")));
        assertThrows(NoSuchElementException.class, () -> room.cancel("nothing", "bob"));
        assertThrows(NoSuchElementException.class, () -> room.move("nothing", "bob", slot("20:00", "21:00")));
    }

    @Test
    void moving_over_the_own_slot() {
        String id = room.book("ada", 3, slot("10:00", "11:00"));
        room.move(id, "ada", slot("10:30", "11:30"));
        assertEquals(List.of(new Booking(id, "ada", 3, slot("10:30", "11:30"))), room.bookings());
        room.book("bob", 2, slot("10:00", "10:30"));
    }

    @Test
    void what_has_happened() {
        String id = room.book("ada", 3, slot("10:00", "11:00"));
        room.move(id, "ada", slot("10:00", "11:00"));
        room.move(id, "ada", slot("12:00", "13:00"));
        room.cancel(id, "ada");
        assertEquals(List.of(new Event.Booked("Blue", id, slot("10:00", "11:00")), new Event.Moved("Blue", id, slot("10:00", "11:00"), slot("12:00", "13:00")),
                new Event.Cancelled("Blue", id)), room.takeEvents());
        assertEquals(List.of(), room.takeEvents());
        assertEquals(List.of(), room.bookings());
    }

    @Test
    void the_list_is_not_the_room() {
        String second = room.book("ada", 1, slot("12:00", "13:00"));
        String first = room.book("ada", 1, slot("10:00", "11:00"));
        assertNotEquals(first, second);
        List<Booking> bookings = room.bookings();
        assertEquals(List.of(first, second), bookings.stream().map(Booking::id).toList());
        try {
            bookings.clear();
        } catch (UnsupportedOperationException e) {
            // also fine
        }
        assertEquals(2, room.bookings().size());
    }
}
