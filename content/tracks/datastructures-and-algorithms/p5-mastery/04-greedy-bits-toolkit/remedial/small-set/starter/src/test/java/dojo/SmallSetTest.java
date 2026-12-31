package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class SmallSetTest {
    @Test
    void three_numbers() {
        SmallSet set = new SmallSet(0).with(5).with(1).with(40);
        assertEquals(List.of(1, 5, 40), set.toList());
        assertEquals(3, set.size());
    }
}
