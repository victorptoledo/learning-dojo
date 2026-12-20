package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class ReadingsTest {
    @Test
    void averages_each_full_window() {
        assertEquals(List.of(3.0, 5.0, 7.0), Readings.movingAverage(List.of(2, 4, 6, 8), 2));
    }
}
