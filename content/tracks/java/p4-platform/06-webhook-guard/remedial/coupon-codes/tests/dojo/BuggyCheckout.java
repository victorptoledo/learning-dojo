package dojo;

import java.util.Optional;

/** StandardCheckout with one bug, chosen by name. */
final class BuggyCheckout implements Checkout {
    private final String bug;
    private final CouponChecker checker;
    private final UsedCoupons used;

    BuggyCheckout(String bug, CouponChecker checker, UsedCoupons used) {
        this.bug = bug;
        this.checker = checker;
        this.used = used;
    }

    @Override
    public long pay(long cents, String code) {
        Optional<Coupon> coupon = checker.check(code);
        if (coupon.isEmpty()) {
            if (bug.equals("marks-fakes")) {
                used.markUsed(code);
            }
            return cents;
        }
        boolean again = used.isUsed(code);
        if (again && !bug.equals("accepts-used")) {
            return cents;
        }
        if (!again && !bug.equals("never-marks")) {
            used.markUsed(code);
        }
        return cents - cents * coupon.get().percent() / 100;
    }
}
