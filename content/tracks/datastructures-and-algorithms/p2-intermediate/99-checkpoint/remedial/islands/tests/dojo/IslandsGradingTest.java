package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import java.util.stream.Collectors;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class IslandsGradingTest {
    static char[][] map(String... rows) {
        return Stream.of(rows).map(String::toCharArray).toArray(char[][]::new);
    }

    /** One wall-to-wall island that winds through the map like a snake. */
    static char[][] snake(int size) {
        char[][] map = new char[size][size];
        for (int row = 0; row < size; row++) {
            Arrays.fill(map[row], row % 2 == 0 ? '#' : '.');
            if (row % 2 == 1) {
                map[row][row % 4 == 1 ? size - 1 : 0] = '#';
            }
        }
        return map;
    }

    @Test
    void corners_do_not_touch() {
        assertEquals(List.of(1, 1, 1, 1, 1), Islands.sizes(map("#.#", ".#.", "#.#")));
        assertEquals(List.of(8), Islands.sizes(map("###", "#.#", "###")));
    }

    @Test
    void empty_maps() {
        assertEquals(List.of(), Islands.sizes(new char[0][]));
        assertEquals(List.of(), Islands.sizes(map("..", "..")));
        assertEquals(-1, Islands.farthest(new char[0][]));
        assertEquals(-1, Islands.farthest(map("..", "..")));
        assertEquals(0, Islands.farthest(map("##", "##")));
    }

    @Test
    void the_same_sizes_as_painting_with_numbers() {
        Random random = new Random(2);
        for (int round = 0; round < 200; round++) {
            char[][] map = new char[random.nextInt(1, 7)][random.nextInt(1, 7)];
            for (char[] row : map) {
                for (int i = 0; i < row.length; i++) {
                    row[i] = random.nextInt(100) < 55 ? '#' : '.';
                }
            }
            char[][] before = Stream.of(map).map(char[]::clone).toArray(char[][]::new);
            assertEquals(slowSizes(map), Islands.sizes(map));
            assertEquals(slowFarthest(map), Islands.farthest(map));
            assertArrayEquals(before, map, "the map was changed");
        }
    }

    /** Every land cell starts with its own number and takes the smallest one around it until nothing changes. */
    static List<Integer> slowSizes(char[][] map) {
        int columns = map[0].length;
        int[] number = new int[map.length * columns];
        Arrays.setAll(number, i -> i);
        for (int again = 0; again < number.length; again++) {
            for (int a = 0; a < number.length; a++) {
                for (int b = 0; b < number.length; b++) {
                    boolean near = Math.abs(a / columns - b / columns) + Math.abs(a % columns - b % columns) == 1;
                    if (near && map[a / columns][a % columns] == '#' && map[b / columns][b % columns] == '#') {
                        number[a] = Math.min(number[a], number[b]);
                    }
                }
            }
        }
        return java.util.stream.IntStream.range(0, number.length).filter(i -> map[i / columns][i % columns] == '#').boxed()
                .collect(Collectors.groupingBy(i -> number[i], Collectors.summingInt(i -> 1)))
                .values().stream().sorted(Collections.reverseOrder()).toList();
    }

    static int slowFarthest(char[][] map) {
        int most = -1;
        for (int r = 0; r < map.length; r++) {
            for (int c = 0; c < map[0].length; c++) {
                int nearest = Integer.MAX_VALUE;
                for (int i = 0; i < map.length; i++) {
                    for (int j = 0; j < map[0].length; j++) {
                        if (map[i][j] == '#') {
                            nearest = Math.min(nearest, Math.abs(i - r) + Math.abs(j - c));
                        }
                    }
                }
                most = nearest == Integer.MAX_VALUE ? -1 : Math.max(most, nearest);
            }
        }
        return most;
    }

    @Test
    void a_very_long_island() {
        assertTimeoutPreemptively(Duration.ofSeconds(10), () -> {
            char[][] map = snake(1500);
            assertEquals(List.of(1500 * 750 + 750), Islands.sizes(map));
        });
    }

    @Test
    void one_search_from_all_land_at_once() {
        assertTimeoutPreemptively(Duration.ofSeconds(10), () -> {
            char[][] map = new char[1000][1000];
            for (char[] row : map) {
                Arrays.fill(row, '.');
            }
            map[0][0] = '#';
            map[999][999] = '#';
            assertEquals(999, Islands.farthest(map));
        });
    }
}
