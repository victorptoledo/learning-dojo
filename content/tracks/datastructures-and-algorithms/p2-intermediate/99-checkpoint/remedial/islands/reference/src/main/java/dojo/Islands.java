package dojo;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Deque;
import java.util.List;

/** Questions about a map with land (#) and water (.). */
public class Islands {
    private static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    /** The sizes of the islands, the biggest first. */
    public static List<Integer> sizes(char[][] map) {
        List<Integer> sizes = new ArrayList<>();
        boolean[][] seen = new boolean[map.length][map.length == 0 ? 0 : map[0].length];
        for (int row = 0; row < map.length; row++) {
            for (int column = 0; column < map[row].length; column++) {
                if (map[row][column] == '#' && !seen[row][column]) {
                    sizes.add(visit(map, seen, row, column));
                }
            }
        }
        sizes.sort(Collections.reverseOrder());
        return sizes;
    }

    private static int visit(char[][] map, boolean[][] seen, int row, int column) {
        Deque<int[]> open = new ArrayDeque<>();
        open.push(new int[] {row, column});
        seen[row][column] = true;
        int size = 0;
        while (!open.isEmpty()) {
            int[] cell = open.pop();
            size++;
            for (int[] step : STEPS) {
                int r = cell[0] + step[0];
                int c = cell[1] + step[1];
                if (inside(map, r, c) && map[r][c] == '#' && !seen[r][c]) {
                    seen[r][c] = true;
                    open.push(new int[] {r, c});
                }
            }
        }
        return size;
    }

    /** The biggest distance from water to the nearest land. */
    public static int farthest(char[][] map) {
        int[][] distance = new int[map.length][map.length == 0 ? 0 : map[0].length];
        Deque<int[]> queue = new ArrayDeque<>();
        for (int row = 0; row < map.length; row++) {
            for (int column = 0; column < map[row].length; column++) {
                distance[row][column] = map[row][column] == '#' ? 0 : -1;
                if (map[row][column] == '#') {
                    queue.add(new int[] {row, column});
                }
            }
        }
        int last = queue.isEmpty() ? -1 : 0;
        while (!queue.isEmpty()) {
            int[] cell = queue.poll();
            last = distance[cell[0]][cell[1]];
            for (int[] step : STEPS) {
                int r = cell[0] + step[0];
                int c = cell[1] + step[1];
                if (inside(map, r, c) && distance[r][c] == -1) {
                    distance[r][c] = last + 1;
                    queue.add(new int[] {r, c});
                }
            }
        }
        return last;
    }

    private static boolean inside(char[][] map, int row, int column) {
        return row >= 0 && row < map.length && column >= 0 && column < map[row].length;
    }
}
