package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.AbstractList;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.Random;
import java.util.TreeMap;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class CompactionGradingTest {
    /** "a1 b2 c-" is a=1, b=2 and a tombstone for c. */
    static List<Entry> run(String text) {
        List<Entry> entries = new ArrayList<>();
        for (String part : text.isEmpty() ? new String[0] : text.split(" ")) {
            entries.add(new Entry(part.substring(0, 1), part.endsWith("-") ? null : part.substring(1)));
        }
        return entries;
    }

    static List<Entry> merged(boolean lastLevel, List<List<Entry>> runs) {
        List<Entry> result = new ArrayList<>();
        Compaction.merge(runs.stream().map(List::iterator).toList(), lastLevel).forEachRemaining(result::add);
        return result;
    }

    @Test
    void tombstones_stay_until_the_last_level() {
        List<List<Entry>> runs = List.of(run("b- d4"), run("a1 b2 c-"), run("b1 c1 e1"));
        assertEquals(run("a1 b- c- d4 e1"), merged(false, runs));
        assertEquals(run("a1 d4 e1"), merged(true, runs));
    }

    @Test
    void a_key_can_come_back() {
        List<List<Entry>> runs = List.of(run("a3"), run("a-"), run("a1"));
        assertEquals(run("a3"), merged(true, runs));
        assertEquals(Optional.of("3"), Compaction.get(runs, "a"));
        assertEquals(Optional.empty(), Compaction.get(runs.subList(1, 3), "a"), "a tombstone hides the older value");
    }

    @Test
    void nothing_to_merge() {
        assertEquals(List.of(), merged(true, List.of()));
        assertEquals(List.of(), merged(true, List.of(run(""), run("a- b-"), run("a1"))));
        Iterator<Entry> one = Compaction.merge(List.of(run("a1").iterator()), true);
        assertTrue(one.hasNext() && one.hasNext() && one.hasNext());
        assertEquals(new Entry("a", "1"), one.next());
        assertFalse(one.hasNext());
        assertThrows(NoSuchElementException.class, one::next);
    }

    @Test
    void the_merge_is_lazy() {
        int[] read = {0};
        Iterator<Entry> endless = IntStream.iterate(0, i -> i + 2).mapToObj(i -> {
            read[0]++;
            return new Entry("%09d".formatted(i), "even");
        }).iterator();
        Iterator<Entry> merged = Compaction.merge(List.of(endless, List.of(new Entry("000000001", "odd")).iterator()), false);
        assertEquals("even", merged.next().value());
        assertEquals("odd", merged.next().value());
        assertEquals("000000002", merged.next().key());
        assertTrue(read[0] <= 6, read[0] + " entries were read for three results");
    }

    @Test
    void get_searches_with_a_binary_search() {
        int[] looks = {0};
        List<Entry> large = new AbstractList<>() {
            @Override
            public Entry get(int i) {
                looks[0]++;
                return new Entry("%09d".formatted(i * 2), "v" + i);
            }

            @Override
            public int size() {
                return 1_000_000;
            }
        };
        assertEquals(Optional.of("v777"), Compaction.get(List.of(large), "000001554"));
        assertEquals(Optional.empty(), Compaction.get(List.of(large), "000001555"));
        assertEquals(Optional.of("v999999"), Compaction.get(List.of(large), "001999998"));
        assertTrue(looks[0] < 200, looks[0] + " looks");
        assertEquals(Optional.empty(), Compaction.get(List.of(), "a"));
    }

    @Test
    void random_runs_like_one_large_map() {
        Random random = new Random(2);
        for (int round = 0; round < 200; round++) {
            List<List<Entry>> runs = new ArrayList<>();
            TreeMap<String, Entry> truth = new TreeMap<>();
            for (int age = 4; age >= 0; age--) {
                TreeMap<String, Entry> one = new TreeMap<>();
                for (int i = 0; i < 15; i++) {
                    String key = "k" + random.nextInt(30);
                    one.put(key, new Entry(key, random.nextInt(3) == 0 ? null : "v" + random.nextInt(100)));
                }
                truth.putAll(one);
                runs.addFirst(List.copyOf(one.values()));
            }
            assertEquals(List.copyOf(truth.values()), merged(false, runs));
            assertEquals(truth.values().stream().filter(e -> !e.deleted()).toList(), merged(true, runs));
            for (int i = 0; i < 30; i++) {
                Entry expected = truth.get("k" + i);
                assertEquals(Optional.ofNullable(expected).map(Entry::value), Compaction.get(runs, "k" + i));
            }
        }
    }
}
