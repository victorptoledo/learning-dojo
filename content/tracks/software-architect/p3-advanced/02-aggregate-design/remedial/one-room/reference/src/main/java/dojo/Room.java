package dojo;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.NoSuchElementException;
import java.util.UUID;

/** A room that guards its own calendar. */
public class Room {
    private final String name;
    private final int seats;
    private final Map<String, Booking> bookings = new HashMap<>();
    private final List<Event> events = new ArrayList<>();

    public Room(String name, int seats) {
        this.name = name;
        this.seats = seats;
    }

    public String book(String organizer, int people, Slot slot) {
        if (people < 1) {
            throw new IllegalArgumentException("nobody comes");
        }
        if (people > seats) {
            throw new Refused("room has " + seats + " seats");
        }
        String id = UUID.randomUUID().toString();
        checkFree(id, slot);
        bookings.put(id, new Booking(id, organizer, people, slot));
        events.add(new Event.Booked(name, id, slot));
        return id;
    }

    public void move(String id, String by, Slot slot) {
        Booking booking = own(id, by);
        checkFree(id, slot);
        if (!slot.equals(booking.slot())) {
            bookings.put(id, new Booking(id, booking.organizer(), booking.people(), slot));
            events.add(new Event.Moved(name, id, booking.slot(), slot));
        }
    }

    public void cancel(String id, String by) {
        own(id, by);
        bookings.remove(id);
        events.add(new Event.Cancelled(name, id));
    }

    private Booking own(String id, String by) {
        Booking booking = bookings.get(id);
        if (booking == null) {
            throw new NoSuchElementException("no booking " + id);
        }
        if (!booking.organizer().equals(by)) {
            throw new Refused("only " + booking.organizer() + " can change this booking");
        }
        return booking;
    }

    private void checkFree(String id, Slot slot) {
        for (Booking other : bookings()) {
            if (!other.id().equals(id) && other.slot().overlaps(slot)) {
                throw new Refused("taken by " + other.organizer());
            }
        }
    }

    public List<Booking> bookings() {
        return bookings.values().stream().sorted(Comparator.comparing(booking -> booking.slot().start())).toList();
    }

    public List<Event> takeEvents() {
        List<Event> taken = List.copyOf(events);
        events.clear();
        return taken;
    }
}
