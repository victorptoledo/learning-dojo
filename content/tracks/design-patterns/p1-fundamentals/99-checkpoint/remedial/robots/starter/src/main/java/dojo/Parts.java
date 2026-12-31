package dojo;

/** The parts that the factory has in stock. */
public class Parts {
    public static Motion wheels() {
        throw new UnsupportedOperationException("todo wheels");
    }

    public static Motion wings(int most) {
        throw new UnsupportedOperationException("todo wings");
    }

    public static Voice silent() {
        throw new UnsupportedOperationException("todo silent");
    }

    public static Voice loud() {
        throw new UnsupportedOperationException("todo loud");
    }

    public static Voice twice(Voice voice) {
        throw new UnsupportedOperationException("todo twice");
    }
}
