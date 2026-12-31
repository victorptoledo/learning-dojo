package dojo;

import java.util.Comparator;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.PriorityQueue;

/** Merges sorted runs, the newest one first. */
public class Compaction {
    /** The next entry of a run. Age 0 is the newest run. */
    private record Head(Entry entry, int age, Iterator<Entry> rest) {}

    private static final class Merge implements Iterator<Entry> {
        private final PriorityQueue<Head> heads =
                new PriorityQueue<>(Comparator.comparing((Head head) -> head.entry().key()).thenComparingInt(Head::age));
        private final boolean lastLevel;
        private Entry next;

        Merge(List<? extends Iterator<Entry>> runs, boolean lastLevel) {
            this.lastLevel = lastLevel;
            for (int age = 0; age < runs.size(); age++) {
                push(runs.get(age), age);
            }
            next = find();
        }

        private void push(Iterator<Entry> run, int age) {
            if (run.hasNext()) {
                heads.add(new Head(run.next(), age, run));
            }
        }

        private Entry take() {
            Head head = heads.remove();
            push(head.rest(), head.age());
            return head.entry();
        }

        private Entry find() {
            while (!heads.isEmpty()) {
                Entry newest = take();
                while (!heads.isEmpty() && heads.element().entry().key().equals(newest.key())) {
                    take();
                }
                if (!(lastLevel && newest.deleted())) {
                    return newest;
                }
            }
            return null;
        }

        @Override
        public boolean hasNext() {
            return next != null;
        }

        @Override
        public Entry next() {
            if (next == null) {
                throw new NoSuchElementException();
            }
            Entry result = next;
            next = find();
            return result;
        }
    }

    public static Iterator<Entry> merge(List<? extends Iterator<Entry>> runs, boolean lastLevel) {
        return new Merge(runs, lastLevel);
    }

    public static Optional<String> get(List<List<Entry>> runs, String key) {
        for (List<Entry> run : runs) {
            int low = 0;
            int high = run.size() - 1;
            while (low <= high) {
                int middle = (low + high) >>> 1;
                Entry entry = run.get(middle);
                int order = entry.key().compareTo(key);
                if (order == 0) {
                    return Optional.ofNullable(entry.value());
                }
                if (order < 0) {
                    low = middle + 1;
                } else {
                    high = middle - 1;
                }
            }
        }
        return Optional.empty();
    }
}
