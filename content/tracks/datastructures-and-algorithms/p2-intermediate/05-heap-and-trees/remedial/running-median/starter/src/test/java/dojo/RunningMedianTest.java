package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class RunningMedianTest {
    @Test
    void three_numbers_and_then_four() {
        var numbers = new RunningMedian();
        numbers.add(9);
        numbers.add(1);
        numbers.add(4);
        assertEquals(4.0, numbers.median());
        numbers.add(5);
        assertEquals(4.5, numbers.median());
    }
}
