package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;

import org.junit.jupiter.api.Test;

class HospitalsTest {
    @Test
    void a_road_with_a_hospital_at_each_end() {
        int[][] roads = {{0, 1, 10}, {1, 2, 10}, {2, 3, 5}};
        Hospitals.Answer[] expected = {
            new Hospitals.Answer(0, 0), new Hospitals.Answer(0, 10), new Hospitals.Answer(3, 5), new Hospitals.Answer(3, 0)
        };
        assertArrayEquals(expected, Hospitals.nearest(4, roads, new int[] {3, 0}));
    }
}
