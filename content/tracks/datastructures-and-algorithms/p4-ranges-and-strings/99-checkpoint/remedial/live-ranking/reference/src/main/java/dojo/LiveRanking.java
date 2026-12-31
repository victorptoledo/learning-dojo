package dojo;

import java.util.HashMap;
import java.util.Map;
import java.util.NoSuchElementException;

/** The places of the players while their points change. */
public class LiveRanking {
    private final int maxPoints;
    /** A Fenwick tree: how many players have each number of points. Points p are at index p + 1. */
    private final int[] tree;
    private final Map<String, Integer> players = new HashMap<>();

    public LiveRanking(int maxPoints) {
        this.maxPoints = maxPoints;
        this.tree = new int[maxPoints + 2];
    }

    public void set(String player, int points) {
        if (points < 0 || points > maxPoints) {
            throw new IllegalArgumentException("points " + points);
        }
        Integer old = players.put(player, points);
        if (old != null) {
            add(old, -1);
        }
        add(points, 1);
    }

    private void add(int points, int change) {
        for (int i = points + 1; i < tree.length; i += i & -i) {
            tree[i] += change;
        }
    }

    /** How many players have at most these points. */
    private int atMost(int points) {
        int count = 0;
        for (int i = points + 1; i > 0; i -= i & -i) {
            count += tree[i];
        }
        return count;
    }

    /** 1 + the number of players with more points. */
    public int place(String player) {
        Integer points = players.get(player);
        if (points == null) {
            throw new NoSuchElementException(player);
        }
        return players.size() - atMost(points) + 1;
    }

    /** The points of the player at a place, from 1. */
    public int pointsAt(int place) {
        if (place < 1 || place > players.size()) {
            throw new IndexOutOfBoundsException(place);
        }
        int fromBelow = players.size() - place + 1;
        int at = 0;
        for (int step = Integer.highestOneBit(tree.length); step > 0; step /= 2) {
            if (at + step < tree.length && tree[at + step] < fromBelow) {
                at += step;
                fromBelow -= tree[at];
            }
        }
        return at;
    }
}
