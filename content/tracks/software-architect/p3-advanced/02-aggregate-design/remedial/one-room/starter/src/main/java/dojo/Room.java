package dojo;

import java.util.List;

/** A room that guards its own calendar. */
public class Room {
    public Room(String name, int seats) {
        // todo
    }

    public String book(String organizer, int people, Slot slot) {
        throw new UnsupportedOperationException("todo book");
    }

    public void move(String id, String by, Slot slot) {
        throw new UnsupportedOperationException("todo move");
    }

    public void cancel(String id, String by) {
        throw new UnsupportedOperationException("todo cancel");
    }

    public List<Booking> bookings() {
        throw new UnsupportedOperationException("todo bookings");
    }

    public List<Event> takeEvents() {
        throw new UnsupportedOperationException("todo takeEvents");
    }
}
