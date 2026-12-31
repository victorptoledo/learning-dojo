package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.time.Clock;
import java.time.DayOfWeek;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.ZoneId;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

class OpeningHoursGradingTest {
    static final String[] HOURS = {"shop.opens=08:30", "shop.closes=12:00", "shop.closed-on=TUESDAY"};

    static ApplicationContextRunner app(String... properties) {
        return new ApplicationContextRunner().withUserConfiguration(ShopConfig.class).withPropertyValues(properties);
    }

    /** GET /open at a moment in May 2030: the 1st is a Wednesday. */
    void at(String moment, boolean open, String message) {
        ZoneId zone = ZoneId.of("America/Sao_Paulo");
        Clock clock = Clock.fixed(LocalDateTime.parse(moment).atZone(zone).toInstant(), zone);
        app(HOURS).withUserConfiguration(OpenController.class).run(context -> {
            assertNull(context.getStartupFailure());
            var controller = withClock(context.getBean(OpenController.class), context.getBean(ShopProperties.class), clock);
            MockMvcBuilders.standaloneSetup(controller).build()
                    .perform(get("/open"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.open").value(open))
                    .andExpect(jsonPath("$.message").value(message));
        });
    }

    /** The same controller with the test's clock, whatever the order of its constructor's parameters. */
    static OpenController withClock(OpenController bean, ShopProperties shop, Clock clock) throws Exception {
        var constructor = bean.getClass().getDeclaredConstructors()[0];
        constructor.setAccessible(true);
        Object[] values = new Object[constructor.getParameterCount()];
        for (int i = 0; i < values.length; i++) {
            values[i] = constructor.getParameterTypes()[i] == Clock.class ? clock : shop;
        }
        return (OpenController) constructor.newInstance(values);
    }

    @Test
    void the_properties_have_real_types() {
        app(HOURS).run(context -> assertEquals(
                new ShopProperties(LocalTime.of(8, 30), LocalTime.of(12, 0), Set.of(DayOfWeek.TUESDAY)),
                context.getBean(ShopProperties.class)));
    }

    @Test
    void there_is_a_clock() {
        app(HOURS).run(context -> assertEquals(ZoneId.systemDefault(), context.getBean(Clock.class).getZone()));
    }

    @Test
    void wrong_hours_stop_the_application() {
        app("shop.opens=18:00", "shop.closes=09:00").run(context -> assertNotNull(context.getStartupFailure()));
        app("shop.opens=09:00", "shop.closes=09:00").run(context -> assertNotNull(context.getStartupFailure()));
        app("shop.opens=nine", "shop.closes=18:00").run(context -> assertNotNull(context.getStartupFailure()));
    }

    @Test
    void no_closed_days_is_fine() {
        app("shop.opens=09:00", "shop.closes=18:00")
                .run(context -> assertEquals(Set.of(), context.getBean(ShopProperties.class).closedOn()));
    }

    @Test
    void open_from_the_first_minute_until_the_last() {
        at("2030-05-01T08:29:59", false, "Closed");
        at("2030-05-01T08:30:00", true, "Open until 12:00");
        at("2030-05-01T11:59:59", true, "Open until 12:00");
        at("2030-05-01T12:00:00", false, "Closed");
    }

    @Test
    void closed_all_day_on_a_closed_day() {
        at("2030-05-06T10:00:00", true, "Open until 12:00");
        at("2030-05-07T10:00:00", false, "Closed");
    }
}
