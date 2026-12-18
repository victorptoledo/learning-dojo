package dojo;

/** Given: handles one webhook request. */
public interface Handler {
    Outcome handle(String payload, String header);
}
