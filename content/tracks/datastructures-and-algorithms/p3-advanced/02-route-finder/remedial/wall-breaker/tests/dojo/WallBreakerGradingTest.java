package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Arrays;
import java.util.List;
import java.util.Random;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class WallBreakerGradingTest {
    static char[][] plan(String... rows) {
        return Stream.of(rows).map(String::toCharArray).toArray(char[][]::new);
    }

    /** Lowers the costs again and again until nothing changes. */
    static int slow(char[][] plan) {
        int rows = plan.length;
        int columns = plan[0].length;
        int[][] cost = new int[rows][columns];
        for (int[] row : cost) {
            Arrays.fill(row, 1_000);
        }
        cost[0][0] = plan[0][0] == '#' ? 1 : 0;
        for (int again = 0; again < rows * columns; again++) {
            for (int r = 0; r < rows; r++) {
                for (int c = 0; c < columns; c++) {
                    int wall = plan[r][c] == '#' ? 1 : 0;
                    if (r > 0) cost[r][c] = Math.min(cost[r][c], cost[r - 1][c] + wall);
                    if (c > 0) cost[r][c] = Math.min(cost[r][c], cost[r][c - 1] + wall);
                    if (r + 1 < rows) cost[r][c] = Math.min(cost[r][c], cost[r + 1][c] + wall);
                    if (c + 1 < columns) cost[r][c] = Math.min(cost[r][c], cost[r][c + 1] + wall);
                }
            }
        }
        return cost[rows - 1][columns - 1];
    }

    static char[][] random(Random random, int rows, int columns, int walls) {
        char[][] plan = new char[rows][columns];
        for (char[] row : plan) {
            for (int i = 0; i < columns; i++) {
                row[i] = random.nextInt(100) < walls ? '#' : '.';
            }
        }
        return plan;
    }

    @Test
    void small_plans() {
        assertEquals(0, WallBreaker.fewestWalls(plan(".")));
        assertEquals(1, WallBreaker.fewestWalls(plan("#")));
        assertEquals(2, WallBreaker.fewestWalls(plan("#.#")));
        assertEquals(5, WallBreaker.fewestWalls(plan("###", "###", "###")));
    }

    @Test
    void a_long_way_around_is_better_than_a_wall() {
        assertEquals(0, WallBreaker.fewestWalls(plan("...", "##.", "...", ".##", "...")));
        assertEquals(0, WallBreaker.fewestWalls(plan(".#...", ".#.#.", ".#.#.", "...#.")));
    }

    @Test
    void the_same_as_a_slow_search_and_the_route_fits() {
        Random random = new Random(4);
        for (int round = 0; round < 300; round++) {
            char[][] plan = random(random, random.nextInt(1, 7), random.nextInt(1, 7), 60);
            char[][] before = Stream.of(plan).map(char[]::clone).toArray(char[][]::new);
            int expected = slow(plan);
            assertEquals(expected, WallBreaker.fewestWalls(plan));
            List<int[]> route = WallBreaker.route(plan);
            assertArrayEquals(new int[] {0, 0}, route.getFirst());
            assertArrayEquals(new int[] {plan.length - 1, plan[0].length - 1}, route.getLast());
            int walls = 0;
            int[] last = null;
            for (int[] cell : route) {
                walls += plan[cell[0]][cell[1]] == '#' ? 1 : 0;
                if (last != null) {
                    assertEquals(1, Math.abs(cell[0] - last[0]) + Math.abs(cell[1] - last[1]), "a jump in the route");
                }
                last = cell;
            }
            assertEquals(expected, walls, "the walls of the route");
            assertArrayEquals(before, plan, "the plan was changed");
        }
    }

    @Test
    void a_big_building() {
        assertTimeoutPreemptively(Duration.ofSeconds(10), () -> {
            char[][] plan = random(new Random(6), 1500, 1500, 50);
            int walls = WallBreaker.fewestWalls(plan);
            int onTheRoute = 0;
            for (int[] cell : WallBreaker.route(plan)) {
                onTheRoute += plan[cell[0]][cell[1]] == '#' ? 1 : 0;
            }
            assertEquals(walls, onTheRoute);
        });
    }
}
