package dojo;

import java.util.Optional;

/** Given: says whether a code is a real coupon. */
public interface CouponChecker {
    Optional<Coupon> check(String code);
}
