package dojo;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/** A diary for tests and for a house without a disk. */
public class MemoryDiary implements Diary {
    private record Visit(LocalDateTime when, String text) {}

    private final List<Visit> visits = new ArrayList<>();

    @Override
    public void write(LocalDateTime when, String text) {
        visits.add(new Visit(when, text));
    }

    @Override
    public long visitsSince(LocalDateTime time) {
        return visits.stream().filter(visit -> !visit.when().isBefore(time)).count();
    }

    public List<String> lines() {
        return visits.stream().map(visit -> visit.when() + " " + visit.text()).toList();
    }
}
