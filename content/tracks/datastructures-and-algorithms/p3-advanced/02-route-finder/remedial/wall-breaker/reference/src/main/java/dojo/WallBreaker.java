package dojo;

import java.util.ArrayDeque;
import java.util.Arrays;
import java.util.Deque;
import java.util.LinkedList;
import java.util.List;

/** Finds the way with the fewest walls. */
public class WallBreaker {
    private static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    /** The cost of every cell, and the cell before it. Cells have the number row * columns + column. */
    private record Search(int[] cost, int[] before) {}

    /** The fewest walls between the first and the last cell, both included. */
    public static int fewestWalls(char[][] plan) {
        int[] cost = search(plan).cost();
        return cost[cost.length - 1];
    }

    /** The cells {row, column} of one such way. */
    public static List<int[]> route(char[][] plan) {
        int columns = plan[0].length;
        int[] before = search(plan).before();
        List<int[]> route = new LinkedList<>();
        for (int cell = before.length - 1; cell != -1; cell = before[cell]) {
            route.addFirst(new int[] {cell / columns, cell % columns});
        }
        return route;
    }

    private static Search search(char[][] plan) {
        int rows = plan.length;
        int columns = plan[0].length;
        int[] cost = new int[rows * columns];
        int[] before = new int[rows * columns];
        Arrays.fill(cost, Integer.MAX_VALUE);
        cost[0] = plan[0][0] == '#' ? 1 : 0;
        before[0] = -1;
        Deque<Integer> open = new ArrayDeque<>();
        open.add(0);
        while (!open.isEmpty()) {
            int cell = open.pollFirst();
            for (int[] step : STEPS) {
                int row = cell / columns + step[0];
                int column = cell % columns + step[1];
                if (row < 0 || row >= rows || column < 0 || column >= columns) {
                    continue;
                }
                int next = row * columns + column;
                int wall = plan[row][column] == '#' ? 1 : 0;
                if (cost[cell] + wall < cost[next]) {
                    cost[next] = cost[cell] + wall;
                    before[next] = cell;
                    if (wall == 0) {
                        open.addFirst(next);
                    } else {
                        open.addLast(next);
                    }
                }
            }
        }
        return new Search(cost, before);
    }
}
