package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Optional;
import org.junit.jupiter.api.Test;

class CouponTest {
    @Test
    void reads_a_code() {
        assertEquals(Optional.of(new Coupon("SPRING", 20, "7f3a9c01")), Coupon.parse("SPRING-20-7f3a9c01"));
    }
}
