package dojo;

import java.util.Optional;

/** Object storage, as the claim check sees it. */
public interface BlobStore {
    void put(String id, byte[] data);

    Optional<byte[]> get(String id);
}
