package dojo;

import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.fail;

import org.junit.jupiter.api.Test;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;

/** A wrong rate must stop the application at startup, naming the setting. */
class StartupGradingTest {
    static void assertStartupFails(String setting, String mentioned) {
        try (ConfigurableApplicationContext context = new SpringApplicationBuilder(DojoApplication.class)
                .web(WebApplicationType.NONE)
                .logStartupInfo(false)
                .run("--" + setting, "--spring.jmx.enabled=false", "--logging.level.root=off")) {
            fail("the application started with " + setting);
        } catch (RuntimeException e) {
            StringBuilder messages = new StringBuilder();
            for (Throwable cause = e; cause != null; cause = cause.getCause()) {
                messages.append(cause.getMessage()).append('\n');
            }
            assertTrue(messages.toString().contains(mentioned),
                    "the startup error should name the setting (" + mentioned + "):\n" + messages);
        }
    }

    @Test
    void a_free_kilo_stops_the_application() {
        assertStartupFails("quotes.carriers.swift.per-kg-cents=0", "perKgCents");
    }

    @Test
    void a_negative_base_price_stops_the_application() {
        assertStartupFails("quotes.carriers.post.base-cents=-1", "baseCents");
    }

    @Test
    void a_carrier_without_a_weight_limit_stops_the_application() {
        assertStartupFails("quotes.carriers.tiny.per-kg-cents=10", "maxGrams");
    }
}
