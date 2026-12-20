package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class WindowsTest {
    @Test
    void fixed_windows_keep_a_short_last_window() {
        assertEquals(List.of(List.of(1, 2), List.of(3, 4), List.of(5)), Windows.fixed(List.of(1, 2, 3, 4, 5), 2));
    }
}
