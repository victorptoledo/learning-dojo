package dojo.tsdb;

import java.io.IOException;

/** A snapshot file that is not one, or was damaged. */
public final class CorruptSnapshotException extends IOException {
    public CorruptSnapshotException(String message) {
        super(message);
    }
}
