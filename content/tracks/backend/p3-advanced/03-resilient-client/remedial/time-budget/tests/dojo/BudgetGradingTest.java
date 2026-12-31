package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class BudgetGradingTest {
    static class MovingClock extends Clock {
        Instant now = Instant.parse("2030-01-01T00:00:00Z");

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }

    final MovingClock clock = new MovingClock();
    final Budget budget = new Budget(ms(1000), clock);
    final List<String> limits = new ArrayList<>();

    static Duration ms(long millis) {
        return Duration.ofMillis(millis);
    }

    void pass(long millis) {
        clock.now = clock.now.plusMillis(millis);
    }

    /** A part that takes some time and writes down its limit. */
    Part part(String name, boolean required, long usual, long takes) {
        return new Part(name, required, ms(usual), limit -> {
            limits.add(name + " " + limit.toMillis());
            pass(takes);
            if (takes > limit.toMillis()) {
                throw new IllegalStateException(name + " timed out");
            }
            return name.toUpperCase();
        });
    }

    @Test
    void the_time_goes_by() {
        assertEquals(ms(1000), budget.left());
        pass(700);
        assertEquals(ms(300), budget.left());
        assertEquals(ms(300), budget.timeout(ms(500)));
        assertEquals(ms(100), budget.timeout(ms(100)));
        pass(300);
        assertEquals(Duration.ZERO, budget.left());
        assertThrows(TooLate.class, () -> budget.timeout(ms(1)));
        pass(5000);
        assertEquals(Duration.ZERO, budget.left());
    }

    @Test
    void a_share_leaves_a_reserve() {
        assertEquals(ms(400), budget.share(ms(400), ms(200)).left());
        assertEquals(ms(800), budget.share(ms(5000), ms(200)).left());
        Budget share = budget.share(ms(400), ms(0));
        pass(300);
        assertEquals(ms(100), share.left());
        assertEquals(ms(700), budget.left());
        assertEquals(Duration.ZERO, budget.share(ms(100), ms(700)).left());
        assertEquals(Duration.ZERO, budget.share(ms(100), ms(2000)).left());
    }

    @Test
    void all_parts_in_time() {
        var page = Page.load(budget, List.of(part("user", true, 50, 60), part("tips", false, 100, 90), part("cart", true, 300, 200)));
        assertEquals("{user=USER, tips=TIPS, cart=CART}", page.toString());
        assertEquals(List.of("user 150", "tips 300", "cart 850"), limits);
    }

    @Test
    void optional_parts_give_way() {
        var page = Page.load(budget, List.of(part("user", true, 300, 850), part("tips", false, 151, 10), part("ads", false, 150, 10), part("cart", true, 500, 100)));
        assertEquals("{user=USER, ads=ADS, cart=CART}", page.toString());
        assertEquals(List.of("user 900", "ads 150", "cart 140"), limits);
    }

    @Test
    void an_optional_part_may_fail() {
        var page = Page.load(budget, List.of(part("tips", false, 100, 400), part("user", true, 100, 100)));
        assertEquals("{user=USER}", page.toString());
        assertEquals(List.of("tips 300", "user 300"), limits);
    }

    @Test
    void a_required_part_may_not() {
        var e = assertThrows(IllegalStateException.class, () -> Page.load(budget, List.of(part("user", true, 100, 400))));
        assertEquals("user timed out", e.getMessage());
        pass(600);
        var late = assertThrows(TooLate.class, () -> Page.load(budget, List.of(part("tips", false, 0, 1), part("cart", true, 1, 1))));
        assertEquals("cart", late.getMessage());
    }
}
