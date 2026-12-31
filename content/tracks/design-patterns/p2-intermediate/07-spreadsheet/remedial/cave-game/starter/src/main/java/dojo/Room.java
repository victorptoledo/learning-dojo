package dojo;

/** A kind of room. There is one object for each name. */
public final class Room {
    private final String name;

    private Room(String name) {
        this.name = name;
    }

    public static Room of(String name) {
        throw new UnsupportedOperationException("todo of");
    }

    public String name() {
        return name;
    }
}
