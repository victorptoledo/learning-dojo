package dojo;

/** How a mail leaves the house. */
public interface Outbox {
    void send(String to, String text);
}
