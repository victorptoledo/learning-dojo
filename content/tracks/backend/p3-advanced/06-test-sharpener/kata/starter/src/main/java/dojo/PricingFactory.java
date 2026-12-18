package dojo;

/** Given: where your tests get the Pricing they test. Always use PricingFactory.create(). */
public final class PricingFactory {
    private static Pricing override;

    private PricingFactory() {
    }

    public static Pricing create() {
        return override != null ? override : new StandardPricing();
    }

    /** Used by the grading tests to run your tests against other implementations. */
    public static void override(Pricing pricing) {
        override = pricing;
    }
}
