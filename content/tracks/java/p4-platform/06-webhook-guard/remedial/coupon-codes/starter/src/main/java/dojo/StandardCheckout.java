package dojo;

import java.util.Optional;

/** Given and correct: your CheckoutTest must pin it down. Do not change it. */
public final class StandardCheckout implements Checkout {
    private final CouponChecker checker;
    private final UsedCoupons used;

    public StandardCheckout(CouponChecker checker, UsedCoupons used) {
        this.checker = checker;
        this.used = used;
    }

    @Override
    public long pay(long cents, String code) {
        Optional<Coupon> coupon = checker.check(code);
        if (coupon.isEmpty() || used.isUsed(code)) {
            return cents;
        }
        used.markUsed(code);
        return cents - cents * coupon.get().percent() / 100;
    }
}
