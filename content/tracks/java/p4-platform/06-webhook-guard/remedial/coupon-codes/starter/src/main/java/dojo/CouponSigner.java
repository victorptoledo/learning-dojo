package dojo;

import java.util.Optional;

/** Makes and checks coupon codes with a secret. */
public final class CouponSigner implements CouponChecker {
    private final byte[] secret;

    public CouponSigner(byte[] secret) {
        this.secret = secret.clone();
    }

    /** The whole code of a new coupon. */
    public String issue(String name, int percent) {
        throw new UnsupportedOperationException("todo issue " + name + " " + percent + " with " + secret.length);
    }

    @Override
    public Optional<Coupon> check(String code) {
        throw new UnsupportedOperationException("todo check " + code);
    }
}
