package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;

import org.junit.jupiter.api.Test;

class InPlaceTest {
    @Test
    void zeros_go_to_the_end() {
        int[] values = {0, 3, 0, 1, 2};
        InPlace.zerosLast(values);
        assertArrayEquals(new int[] {3, 1, 2, 0, 0}, values);
    }
}
