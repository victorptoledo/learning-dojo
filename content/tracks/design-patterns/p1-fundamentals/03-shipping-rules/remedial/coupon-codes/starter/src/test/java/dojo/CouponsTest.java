package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class CouponsTest {
    @Test
    void the_better_of_two() {
        Coupon best = Coupons.bestOf(List.of(Coupons.percent(10), Coupons.minus(500)));
        assertEquals(500, best.apply(1000));
        assertEquals(9000, best.apply(10000));
    }
}
