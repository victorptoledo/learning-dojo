package dojo;

/** A key with its value. Without a value it is a tombstone: the key was deleted. */
public record Entry(String key, String value) {
    public boolean deleted() {
        return value == null;
    }
}
