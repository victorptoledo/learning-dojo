package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

/** Each test pins one rule at its boundary. */
class PricingTest {
    static long total(String coupon, Tier tier, Line... lines) {
        return PricingFactory.create().total(List.of(lines), coupon, tier);
    }

    @Test
    void a_small_order_pays_shipping() {
        assertEquals(1_499, total(null, Tier.STANDARD, new Line("mug", 1_000, 1)));
    }

    @Test
    void shipping_stops_at_exactly_3000() {
        assertEquals(3_000, total(null, Tier.STANDARD, new Line("mug", 1_000, 3)));
        assertEquals(2_999 + 499, total(null, Tier.STANDARD, new Line("pen", 2_999, 1)));
    }

    @Test
    void quantities_must_be_between_1_and_100() {
        assertThrows(IllegalArgumentException.class, () -> total(null, Tier.STANDARD, new Line("pen", 100, 0)));
        assertThrows(IllegalArgumentException.class, () -> total(null, Tier.STANDARD, new Line("pen", 100, 101)));
        assertEquals(9_000, total(null, Tier.STANDARD, new Line("pen", 100, 100)));
    }

    @Test
    void an_empty_cart_is_refused() {
        assertThrows(IllegalArgumentException.class, () -> total(null, Tier.STANDARD));
    }

    @Test
    void ten_units_get_the_bulk_discount_and_nine_do_not() {
        assertEquals(9_000, total(null, Tier.STANDARD, new Line("mug", 1_000, 9)));
        assertEquals(9_000, total(null, Tier.STANDARD, new Line("mug", 1_000, 10)));
    }

    @Test
    void the_bulk_discount_rounds_the_line_not_each_unit() {
        // 10 x 15 = 150, 10 % off = 135 (per unit it would be 13 x 10 = 130), plus shipping
        assertEquals(135 + 499, total(null, Tier.STANDARD, new Line("clip", 15, 10)));
    }

    @Test
    void the_coupon_needs_a_subtotal_of_at_least_5000() {
        assertEquals(4_999, total("SAVE5", Tier.STANDARD, new Line("lamp", 4_999, 1)));
        assertEquals(4_500, total("SAVE5", Tier.STANDARD, new Line("lamp", 5_000, 1)));
    }

    @Test
    void unknown_coupons_are_refused() {
        assertThrows(IllegalArgumentException.class, () -> total("FREE", Tier.STANDARD, new Line("lamp", 5_000, 1)));
    }

    @Test
    void gold_comes_after_the_coupon() {
        // 5 200 - 500 = 4 700, then 5 % off = 4 465; gold first would give 4 940 and no coupon
        assertEquals(4_465, total("SAVE5", Tier.GOLD, new Line("lamp", 5_200, 1)));
    }

    @Test
    void gold_rounds_down() {
        // 3 010 x 0.95 = 2 859.5 -> 2 859, below 3 000 so shipping is added
        assertEquals(2_859 + 499, total(null, Tier.GOLD, new Line("lamp", 3_010, 1)));
    }
}
