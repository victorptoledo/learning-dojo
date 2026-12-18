package dojo;

public final class ClaimCheck {
    private final BlobStore store;
    private final int inlineLimit;

    public ClaimCheck(BlobStore store, int inlineLimit) {
        this.store = store;
        this.inlineLimit = inlineLimit;
    }

    public Envelope wrap(byte[] payload) {
        return new Envelope(payload, null);
    }

    public byte[] unwrap(Envelope envelope) {
        return envelope.inline();
    }
}
