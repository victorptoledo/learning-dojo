package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.charset.StandardCharsets;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.junit.platform.engine.discovery.DiscoverySelectors;
import org.junit.platform.launcher.core.LauncherDiscoveryRequestBuilder;
import org.junit.platform.launcher.core.LauncherFactory;
import org.junit.platform.launcher.listeners.SummaryGeneratingListener;
import org.junit.platform.launcher.listeners.TestExecutionSummary;

class CouponGradingTest {
    private static final CouponSigner SIGNER = new CouponSigner("tea time".getBytes(StandardCharsets.UTF_8));

    private static TestExecutionSummary runYourTests(CheckoutFactory.Maker maker) {
        CheckoutFactory.override(maker);
        try {
            var request = LauncherDiscoveryRequestBuilder.request()
                    .selectors(DiscoverySelectors.selectClass("dojo.CheckoutTest"))
                    .build();
            var listener = new SummaryGeneratingListener();
            LauncherFactory.create().execute(request, listener);
            return listener.getSummary();
        } finally {
            CheckoutFactory.override(null);
        }
    }

    private static void caught(String bug, String hint) {
        var summary = runYourTests((checker, used) -> new BuggyCheckout(bug, checker, used));
        assertTrue(summary.getTotalFailureCount() > 0, "no test of yours fails with this bug: " + hint);
    }

    @Test
    void refuses_other_shapes() {
        String[] bad = {null, "", "SPRING-20", "SP-20-7f3a9c01", "ABCDEFGHIJK-20-7f3a9c01", "Spring-20-7f3a9c01",
            "SPRING-0-7f3a9c01", "SPRING-05-7f3a9c01", "SPRING-100-7f3a9c01", "SPRING-20-7F3A9C01",
            "SPRING-20-7f3a9c0", "SPRING-20-7f3a9c011", " SPRING-20-7f3a9c01", "SPRING-20-7f3a9c01\n"};
        for (String code : bad) {
            assertEquals(Optional.empty(), Coupon.parse(code), "code: " + code);
        }
        assertTrue(Coupon.parse("ABC-1-00000000").isPresent());
        assertTrue(Coupon.parse("ABCDEFGHIJ-99-ffffffff").isPresent());
    }

    @Test
    void the_signature_is_an_hmac() {
        assertEquals("SPRING-20-5331a9cf", SIGNER.issue("SPRING", 20));
    }

    @Test
    void checks_its_own_coupons() {
        assertEquals("AUTUMN", SIGNER.check(SIGNER.issue("AUTUMN", 5)).orElseThrow().name());
        assertNotEquals(SIGNER.issue("AUTUMN", 5), SIGNER.issue("AUTUMN", 50));
    }

    @Test
    void refuses_a_changed_or_foreign_coupon() {
        String code = SIGNER.issue("SPRING", 20);
        assertEquals(Optional.empty(), SIGNER.check(code.replace("-20-", "-90-")));
        assertEquals(Optional.empty(), SIGNER.check("SPRING-20-00000000"));
        assertEquals(Optional.empty(), SIGNER.check("nonsense"));
        assertEquals(Optional.empty(), new CouponSigner(new byte[] {1}).check(code));
    }

    @Test
    void your_tests_pass_with_the_real_checkout() {
        var summary = runYourTests(StandardCheckout::new);
        assertEquals(0, summary.getTotalFailureCount(), "a test in CheckoutTest fails with StandardCheckout");
        assertTrue(summary.getTestsFoundCount() >= 3, "want at least 3 tests, found " + summary.getTestsFoundCount());
    }

    @Test
    void your_tests_catch_a_coupon_used_twice() {
        caught("accepts-used", "what must a used code cost?");
    }

    @Test
    void your_tests_catch_a_coupon_that_is_never_marked() {
        caught("never-marks", "verify that markUsed gets the code");
    }

    @Test
    void your_tests_catch_a_fake_code_that_is_marked() {
        caught("marks-fakes", "a code that is not real must never be marked");
    }
}
