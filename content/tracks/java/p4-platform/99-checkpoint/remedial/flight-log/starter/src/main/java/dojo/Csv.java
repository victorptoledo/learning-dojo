package dojo;

import java.io.IOException;
import java.nio.file.Path;
import java.util.List;

/** Writes records as CSV. */
public final class Csv {
    private Csv() {}

    /** Replaces the file with a header and one line for each row. */
    public static <R extends Record> void write(Path file, Class<R> type, List<R> rows) throws IOException {
        throw new UnsupportedOperationException("todo write " + rows.size() + " " + type + " to " + file);
    }
}
