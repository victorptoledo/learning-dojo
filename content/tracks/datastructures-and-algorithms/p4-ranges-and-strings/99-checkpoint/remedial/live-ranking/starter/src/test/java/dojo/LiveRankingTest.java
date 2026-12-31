package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class LiveRankingTest {
    @Test
    void equal_points_share_a_place() {
        var ranking = new LiveRanking(1_000);
        ranking.set("ada", 50);
        ranking.set("linus", 80);
        ranking.set("grace", 80);
        assertEquals(1, ranking.place("linus"));
        assertEquals(1, ranking.place("grace"));
        assertEquals(3, ranking.place("ada"));
    }
}
