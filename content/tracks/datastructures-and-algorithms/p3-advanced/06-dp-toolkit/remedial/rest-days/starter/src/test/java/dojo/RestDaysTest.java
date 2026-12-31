package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class RestDaysTest {
    @Test
    void the_best_day_is_not_always_worth_it() {
        int[] pay = {3, 2, 5, 10, 7};
        assertEquals(15, RestDays.most(pay));
        assertEquals(List.of(0, 2, 4), RestDays.days(pay));
    }
}
