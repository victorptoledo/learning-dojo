package dojo;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

/** Given: a blob store in memory that counts its writes. */
public final class InMemoryBlobStore implements BlobStore {
    private final Map<String, byte[]> blobs = new HashMap<>();
    private int puts;

    @Override
    public synchronized void put(String id, byte[] data) {
        puts++;
        blobs.put(id, data.clone());
    }

    @Override
    public synchronized Optional<byte[]> get(String id) {
        byte[] data = blobs.get(id);
        return data == null ? Optional.empty() : Optional.of(data.clone());
    }

    public synchronized int puts() {
        return puts;
    }

    /** For tests: replace a stored blob behind the claim check's back. */
    public synchronized void tamper(String id, byte[] data) {
        blobs.put(id, data.clone());
    }
}
