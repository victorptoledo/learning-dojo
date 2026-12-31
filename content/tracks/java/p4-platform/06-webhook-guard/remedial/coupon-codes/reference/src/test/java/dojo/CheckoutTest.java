package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class CheckoutTest {
    private static final Optional<Coupon> SPRING = Optional.of(new Coupon("SPRING", 20, "7f3a9c01"));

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
    void a_coupon_takes_its_percentage_off_and_is_marked() {
        when(checker.check("code")).thenReturn(SPRING);

        assertEquals(800, checkout.pay(1000, "code"));
        verify(used).markUsed("code");
    }

    @Test
    void a_used_coupon_changes_nothing() {
        when(checker.check("code")).thenReturn(SPRING);
        when(used.isUsed("code")).thenReturn(true);

        assertEquals(1000, checkout.pay(1000, "code"));
        verify(used, never()).markUsed(any());
    }

    @Test
    void a_code_that_is_not_real_is_never_marked() {
        when(checker.check("fake")).thenReturn(Optional.empty());

        assertEquals(1000, checkout.pay(1000, "fake"));
        verify(used, never()).markUsed(any());
    }
}
