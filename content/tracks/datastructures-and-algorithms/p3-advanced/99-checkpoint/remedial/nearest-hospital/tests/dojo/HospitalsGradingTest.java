package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import dojo.Hospitals.Answer;
import java.time.Duration;
import java.util.Arrays;
import java.util.Random;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class HospitalsGradingTest {
    /** The distances between all towns, with three loops. */
    static Answer[] slow(int towns, int[][] roads, int[] hospitals) {
        long far = Long.MAX_VALUE / 4;
        long[][] minutes = new long[towns][towns];
        for (int i = 0; i < towns; i++) {
            Arrays.fill(minutes[i], far);
            minutes[i][i] = 0;
        }
        for (int[] road : roads) {
            minutes[road[0]][road[1]] = Math.min(minutes[road[0]][road[1]], road[2]);
            minutes[road[1]][road[0]] = Math.min(minutes[road[1]][road[0]], road[2]);
        }
        for (int via = 0; via < towns; via++) {
            for (int a = 0; a < towns; a++) {
                for (int b = 0; b < towns; b++) {
                    minutes[a][b] = Math.min(minutes[a][b], minutes[a][via] + minutes[via][b]);
                }
            }
        }
        return IntStream.range(0, towns).mapToObj(town -> {
            Answer best = new Answer(-1, -1);
            for (int hospital : Arrays.stream(hospitals).sorted().toArray()) {
                if (minutes[town][hospital] < (best.hospital() == -1 ? far : best.minutes())) {
                    best = new Answer(hospital, minutes[town][hospital]);
                }
            }
            return best;
        }).toArray(Answer[]::new);
    }

    @Test
    void the_same_as_all_distances() {
        Random random = new Random(12);
        for (int round = 0; round < 400; round++) {
            int towns = random.nextInt(1, 9);
            int[][] roads = new int[random.nextInt(0, 12)][];
            for (int i = 0; i < roads.length; i++) {
                roads[i] = new int[] {random.nextInt(towns), random.nextInt(towns), random.nextInt(0, 4)};
            }
            int[] hospitals = random.ints(random.nextInt(0, 4), 0, towns).distinct().toArray();
            assertArrayEquals(slow(towns, roads, hospitals), Hospitals.nearest(towns, roads, hospitals),
                    Arrays.deepToString(roads) + " hospitals " + Arrays.toString(hospitals));
        }
    }

    @Test
    void a_tie_goes_to_the_smaller_number() {
        int[][] roads = {{0, 1, 3}, {1, 2, 3}};
        assertEquals(new Answer(0, 3), Hospitals.nearest(3, roads, new int[] {2, 0})[1]);
        assertEquals(new Answer(0, 3), Hospitals.nearest(3, roads, new int[] {0, 2})[1]);
    }

    @Test
    void a_country_with_many_hospitals() {
        assertTimeoutPreemptively(Duration.ofSeconds(10), () -> {
            int towns = 200_000;
            Random random = new Random(1);
            int[][] roads = new int[400_000][];
            for (int i = 0; i < roads.length; i++) {
                int a = i < towns - 1 ? i : random.nextInt(towns);
                int b = i < towns - 1 ? i + 1 : random.nextInt(towns);
                roads[i] = new int[] {a, b, random.nextInt(1, 100)};
            }
            Answer[] answers = Hospitals.nearest(towns, roads, IntStream.range(0, 20_000).toArray());
            assertEquals(new Answer(7, 0), answers[7]);
            for (int[] road : roads) {
                if (Math.abs(answers[road[0]].minutes() - answers[road[1]].minutes()) > road[2]) {
                    throw new AssertionError("a neighbour knows a shorter way: " + Arrays.toString(road));
                }
            }
        });
    }

    @Test
    void a_very_long_way() {
        int[][] roads = IntStream.range(0, 9).mapToObj(i -> new int[] {i, i + 1, Integer.MAX_VALUE}).toArray(int[][]::new);
        assertEquals(new Answer(0, 9L * Integer.MAX_VALUE), Hospitals.nearest(10, roads, new int[] {0})[9]);
    }
}
