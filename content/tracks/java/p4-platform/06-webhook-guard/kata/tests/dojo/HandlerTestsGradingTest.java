package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.junit.platform.engine.discovery.DiscoverySelectors;
import org.junit.platform.launcher.Launcher;
import org.junit.platform.launcher.LauncherDiscoveryRequest;
import org.junit.platform.launcher.core.LauncherDiscoveryRequestBuilder;
import org.junit.platform.launcher.core.LauncherFactory;
import org.junit.platform.launcher.listeners.SummaryGeneratingListener;
import org.junit.platform.launcher.listeners.TestExecutionSummary;

/** Runs your WebhookHandlerTest against StandardHandler and against each mutant. */
class HandlerTestsGradingTest {
    static TestExecutionSummary runYourTests(HandlerFactory.Maker maker) {
        HandlerFactory.override(maker);
        try {
            LauncherDiscoveryRequest request = LauncherDiscoveryRequestBuilder.request()
                    .selectors(DiscoverySelectors.selectClass("dojo.WebhookHandlerTest"))
                    .build();
            Launcher launcher = LauncherFactory.create();
            SummaryGeneratingListener listener = new SummaryGeneratingListener();
            launcher.execute(request, listener);
            return listener.getSummary();
        } finally {
            HandlerFactory.override(null);
        }
    }

    static void assertKilled(String bug, String hint) {
        TestExecutionSummary summary = runYourTests((v, l, a) -> new MutantHandler(bug, v, l, a));
        assertTrue(summary.getTestsFoundCount() > 0, "your tests did not run");
        assertTrue(summary.getTotalFailureCount() > 0, "mutant '" + bug + "' survived: no test failed. Hint: " + hint);
    }

    @Test
    void your_handler_tests_pass_against_the_real_handler() {
        TestExecutionSummary summary = runYourTests(StandardHandler::new);
        assertEquals(0, summary.getTotalFailureCount(), "a test in WebhookHandlerTest fails against StandardHandler");
        assertTrue(summary.getTestsFoundCount() >= 5, "found " + summary.getTestsFoundCount() + " tests, want at least 5");
    }

    @Test
    void kills_the_mutant_that_records_duplicates() {
        assertKilled("duplicate-recorded", "a seen event must never reach record: verify(log, never())");
    }

    @Test
    void kills_the_mutant_that_forgets_to_page() {
        assertKilled("no-alert", "verify that alerts.forgery gets the header");
    }

    @Test
    void kills_the_mutant_that_pages_on_stale_requests() {
        assertKilled("alert-on-stale", "a stale request touches neither the log nor the alerts");
    }

    @Test
    void kills_the_mutant_that_hashes_the_wrong_thing() {
        assertKilled("wrong-id", "check the exact event id passed to record: the SHA-256 of the payload");
    }

    @Test
    void kills_the_mutant_that_accepts_stale_requests() {
        assertKilled("accept-stale", "what must a STALE verdict return, and what must it not touch?");
    }
}
