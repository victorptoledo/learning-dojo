package dojo;

/** A message on the bus: either the payload itself (inline) or a claim on the blob store. */
public record Envelope(byte[] inline, String claim) {
    public boolean isClaim() {
        return claim != null;
    }
}
