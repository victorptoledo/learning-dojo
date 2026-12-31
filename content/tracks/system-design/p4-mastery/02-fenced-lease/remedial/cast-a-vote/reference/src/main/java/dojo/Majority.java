package dojo;

import java.util.List;

/** What more than half of the servers agree on. */
public class Majority {
    public static boolean elected(int votes, int servers) {
        return votes > servers / 2;
    }

    public static long committed(List<Long> matchIndexes) {
        // From small to large, a majority is at this place or behind it.
        return matchIndexes.stream().sorted().skip((matchIndexes.size() - 1) / 2).findFirst().orElseThrow();
    }
}
