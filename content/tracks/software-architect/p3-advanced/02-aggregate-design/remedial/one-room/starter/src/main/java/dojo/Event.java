package dojo;

public sealed interface Event {
    record Booked(String room, String id, Slot slot) implements Event {}

    record Moved(String room, String id, Slot from, Slot to) implements Event {}

    record Cancelled(String room, String id) implements Event {}
}
