package dojo.library;

/** Port: tells a member something. */
@FunctionalInterface
public interface Notifier {
    void send(String member, String message);
}
