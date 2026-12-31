package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class PropertyTest {
    @Test
    void a_rule_that_is_wrong_from_ten_on() {
        assertEquals(Optional.of(List.of(10)), Property.counterexample(list -> list.stream().allMatch(n -> n < 10), 1));
    }
}
