package dojo;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

/**
 * Claim check: small payloads travel inline; large ones go to the blob store under their
 * content hash, and the message carries only the claim.
 */
public final class ClaimCheck {
    private final BlobStore store;
    private final int inlineLimit;

    public ClaimCheck(BlobStore store, int inlineLimit) {
        if (inlineLimit < 0) {
            throw new IllegalArgumentException("inlineLimit must not be negative");
        }
        this.store = store;
        this.inlineLimit = inlineLimit;
    }

    public Envelope wrap(byte[] payload) {
        if (payload.length <= inlineLimit) {
            return new Envelope(payload.clone(), null);
        }
        String id = "sha256:" + sha256(payload);
        if (store.get(id).isEmpty()) {
            store.put(id, payload);
        }
        return new Envelope(null, id);
    }

    public byte[] unwrap(Envelope envelope) {
        if (!envelope.isClaim()) {
            return envelope.inline().clone();
        }
        String id = envelope.claim();
        byte[] payload = store.get(id).orElseThrow(() -> new IllegalStateException("claim not found: " + id));
        if (!id.equals("sha256:" + sha256(payload))) {
            throw new IllegalStateException("claim corrupted: " + id);
        }
        return payload;
    }

    private static String sha256(byte[] data) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
