package dojo;

import java.time.LocalDateTime;
import java.util.List;

/** A diary for tests and for a house without a disk. */
public class MemoryDiary implements Diary {
    @Override
    public void write(LocalDateTime when, String text) {
        throw new UnsupportedOperationException("todo write");
    }

    @Override
    public long visitsSince(LocalDateTime time) {
        throw new UnsupportedOperationException("todo visitsSince");
    }

    public List<String> lines() {
        throw new UnsupportedOperationException("todo lines");
    }
}
