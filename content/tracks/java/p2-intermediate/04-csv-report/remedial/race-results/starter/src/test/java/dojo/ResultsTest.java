package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class ResultsTest {
    @Test
    void reads_a_line() {
        assertEquals(List.of(new Run("Ada", "Owls", 1265)), Results.parse("Ada;Owls;21:05"));
    }
}
