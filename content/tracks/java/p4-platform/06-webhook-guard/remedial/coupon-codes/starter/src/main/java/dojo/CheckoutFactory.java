package dojo;

/** Given: where your tests get the Checkout. Always use CheckoutFactory.create(...). */
public final class CheckoutFactory {
    /** Builds a checkout from its collaborators. */
    @FunctionalInterface
    public interface Maker {
        Checkout make(CouponChecker checker, UsedCoupons used);
    }

    private static Maker override;

    private CheckoutFactory() {}

    public static Checkout create(CouponChecker checker, UsedCoupons used) {
        return override != null ? override.make(checker, used) : new StandardCheckout(checker, used);
    }

    /** Used by the grading tests to run your tests against other implementations. */
    public static void override(Maker maker) {
        override = maker;
    }
}
