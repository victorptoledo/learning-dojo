package dojo;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** A kind of room. There is one object for each name. */
public final class Room {
    private static final Map<String, Room> ROOMS = new ConcurrentHashMap<>();

    private final String name;

    private Room(String name) {
        this.name = name;
    }

    public static Room of(String name) {
        return ROOMS.computeIfAbsent(name, Room::new);
    }

    public String name() {
        return name;
    }
}
