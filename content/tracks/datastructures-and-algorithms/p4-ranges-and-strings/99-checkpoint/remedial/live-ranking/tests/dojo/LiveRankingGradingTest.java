package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.NoSuchElementException;
import java.util.Random;
import org.junit.jupiter.api.Test;

class LiveRankingGradingTest {
    @Test
    void the_same_as_sorting_after_each_change() {
        Random random = new Random(31);
        for (int round = 0; round < 150; round++) {
            int max = random.nextInt(0, 12);
            var ranking = new LiveRanking(max);
            Map<String, Integer> all = new HashMap<>();
            for (int step = 0; step < 25; step++) {
                String player = "p" + random.nextInt(8);
                int points = random.nextInt(max + 1);
                ranking.set(player, points);
                all.put(player, points);
                List<Integer> sorted = all.values().stream().sorted(Collections.reverseOrder()).toList();
                for (var entry : all.entrySet()) {
                    assertEquals(sorted.indexOf(entry.getValue()) + 1, ranking.place(entry.getKey()));
                }
                for (int place = 1; place <= sorted.size(); place++) {
                    assertEquals(sorted.get(place - 1), ranking.pointsAt(place), "place " + place + " of " + sorted);
                }
            }
        }
    }

    @Test
    void wrong_questions() {
        var ranking = new LiveRanking(10);
        assertThrows(IndexOutOfBoundsException.class, () -> ranking.pointsAt(1));
        ranking.set("ada", 5);
        assertThrows(NoSuchElementException.class, () -> ranking.place("nobody"));
        assertThrows(IndexOutOfBoundsException.class, () -> ranking.pointsAt(0));
        assertThrows(IndexOutOfBoundsException.class, () -> ranking.pointsAt(2));
    }

    @Test
    void refused_points_change_nothing() {
        var ranking = new LiveRanking(10);
        ranking.set("ada", 5);
        assertThrows(IllegalArgumentException.class, () -> ranking.set("ada", 11));
        assertThrows(IllegalArgumentException.class, () -> ranking.set("bob", -1));
        assertEquals(5, ranking.pointsAt(1));
        assertThrows(NoSuchElementException.class, () -> ranking.place("bob"));
    }

    @Test
    void many_players_and_many_changes() {
        assertTimeoutPreemptively(Duration.ofSeconds(10), () -> {
            var ranking = new LiveRanking(1_000_000);
            String[] names = new String[100_000];
            for (int i = 0; i < names.length; i++) {
                names[i] = "player" + i;
                ranking.set(names[i], i);
            }
            for (int i = 0; i < 400_000; i++) {
                String name = names[i % names.length];
                ranking.set(name, 200_000 + i);
                if (ranking.place(name) != 1 || ranking.pointsAt(1) != 200_000 + i) {
                    throw new AssertionError("wrong after change " + i);
                }
            }
            assertEquals(500_000, ranking.pointsAt(100_000));
        });
    }
}
