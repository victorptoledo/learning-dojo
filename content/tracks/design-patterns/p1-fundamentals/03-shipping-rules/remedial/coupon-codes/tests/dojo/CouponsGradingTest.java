package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class CouponsGradingTest {
    @Test
    void each_kind_alone() {
        assertEquals(900, Coupons.percent(10).apply(999));
        assertEquals(0, Coupons.percent(100).apply(999));
        assertEquals(999, Coupons.percent(0).apply(999));
        assertEquals(499, Coupons.minus(500).apply(999));
        assertEquals(0, Coupons.minus(500).apply(300));
    }

    @Test
    void a_minimum_for_any_coupon() {
        Coupon coupon = Coupons.from(3000, Coupons.minus(1000));
        assertEquals(2999, coupon.apply(2999));
        assertEquals(2000, coupon.apply(3000));
    }

    @Test
    void a_coupon_that_nobody_knew_before_fits() {
        Coupon roundDown = cents -> cents / 100 * 100;
        assertEquals(1900, Coupons.bestOf(List.of(Coupons.minus(5), roundDown)).apply(1999));
        assertEquals(1900, Coupons.from(1000, roundDown).apply(1999));
        assertEquals(1999, Coupons.bestOf(List.of()).apply(1999));
    }

    @Test
    void codes() {
        assertEquals(900, Coupons.parse("P10").apply(1000));
        assertEquals(500, Coupons.parse("M500").apply(1000));
        assertEquals(1000, Coupons.parse("F3000:P10").apply(1000));
        assertEquals(2700, Coupons.parse("F3000:P10").apply(3000));
        assertEquals(1500, Coupons.parse("F1000:F2000:M500").apply(2000));
        assertEquals(1500, Coupons.parse("F1000:F2000:M500").apply(1500));
    }

    @Test
    void codes_that_mean_nothing() {
        assertEquals(1000, Coupons.parse("P0").apply(1000));
        for (String code : new String[] {null, "", "P", "P101", "X10", "p10", "P-1", "P10 ", "F3000", "F3000:", "F3000:F2000:X"}) {
            var e = assertThrows(IllegalArgumentException.class, () -> Coupons.parse(code), "" + code);
            assertEquals("unknown coupon: " + code, e.getMessage());
        }
    }
}
