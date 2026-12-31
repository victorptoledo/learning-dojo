package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.when;

import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class CheckoutTest {
    @Mock
    CouponChecker checker;

    @Mock
    UsedCoupons used;

    Checkout checkout;

    @BeforeEach
    void setUp() {
        checkout = CheckoutFactory.create(checker, used);
    }

    @Test
    void a_coupon_takes_its_percentage_off() {
        when(checker.check("code")).thenReturn(Optional.of(new Coupon("SPRING", 20, "7f3a9c01")));

        assertEquals(800, checkout.pay(1000, "code"));
    }

    // Yours: what must happen to a used code, to a code that is not real, and after a payment?
}
