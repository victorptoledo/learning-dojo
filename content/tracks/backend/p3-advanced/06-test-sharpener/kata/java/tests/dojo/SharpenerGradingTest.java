package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.junit.platform.launcher.Launcher;
import org.junit.platform.launcher.LauncherDiscoveryRequest;
import org.junit.platform.launcher.core.LauncherDiscoveryRequestBuilder;
import org.junit.platform.launcher.core.LauncherFactory;
import org.junit.platform.launcher.listeners.SummaryGeneratingListener;
import org.junit.platform.launcher.listeners.TestExecutionSummary;
import org.junit.platform.engine.discovery.DiscoverySelectors;

/** Runs your PricingTest against the real rules and against each mutant. */
class SharpenerGradingTest {
    static TestExecutionSummary runYourTests(Pricing implementation) {
        PricingFactory.override(implementation);
        try {
            LauncherDiscoveryRequest request = LauncherDiscoveryRequestBuilder.request()
                    .selectors(DiscoverySelectors.selectClass("dojo.PricingTest"))
                    .build();
            Launcher launcher = LauncherFactory.create();
            SummaryGeneratingListener listener = new SummaryGeneratingListener();
            launcher.execute(request, listener);
            return listener.getSummary();
        } finally {
            PricingFactory.override(null);
        }
    }

    static void assertKilled(String bug, String hint) {
        TestExecutionSummary summary = runYourTests(new MutantPricing(bug));
        assertTrue(summary.getTestsSucceededCount() > 0 || summary.getTotalFailureCount() > 0, "your tests did not run");
        assertTrue(summary.getTotalFailureCount() > 0, "mutant '" + bug + "' survived: no test failed. Hint: " + hint);
    }

    @Test
    void your_tests_pass_against_the_real_rules() {
        TestExecutionSummary summary = runYourTests(new StandardPricing());
        assertEquals(0, summary.getTotalFailureCount(), "a test fails against the correct implementation");
    }

    @Test
    void you_wrote_at_least_six_tests() {
        TestExecutionSummary summary = runYourTests(new StandardPricing());
        assertTrue(summary.getTestsFoundCount() >= 6, "found " + summary.getTestsFoundCount() + " tests");
    }

    @Test
    void kills_the_bulk_boundary_mutant() {
        assertKilled("bulk-boundary", "exactly 10 units");
    }

    @Test
    void kills_the_unit_rounding_mutant() {
        assertKilled("unit-rounding", "a bulk line whose unit price is not a multiple of 10");
    }

    @Test
    void kills_the_quantity_zero_mutant() {
        assertKilled("quantity-zero", "a line with 0 units");
    }

    @Test
    void kills_the_quantity_101_mutant() {
        assertKilled("quantity-101", "a line with 101 units");
    }

    @Test
    void kills_the_empty_cart_mutant() {
        assertKilled("empty-cart", "no lines at all");
    }

    @Test
    void kills_the_coupon_boundary_mutant() {
        assertKilled("coupon-boundary", "a subtotal of exactly 5 000 with SAVE5");
    }

    @Test
    void kills_the_unknown_coupon_mutant() {
        assertKilled("unknown-coupon", "a coupon that does not exist");
    }

    @Test
    void kills_the_gold_before_coupon_mutant() {
        assertKilled("gold-before-coupon", "a GOLD order just above 5 000 with SAVE5");
    }

    @Test
    void kills_the_gold_rounding_mutant() {
        assertKilled("gold-rounding", "a GOLD amount whose 95 % ends in .5 or more");
    }

    @Test
    void kills_the_shipping_boundary_mutant() {
        assertKilled("shipping-boundary", "an amount of exactly 3 000");
    }
}
