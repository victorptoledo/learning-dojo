package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class RolloutControllerGradingTest {
    static final Verdict PROMOTE = new Verdict(Decision.PROMOTE, List.of());
    static final Verdict HOLD = new Verdict(Decision.HOLD, List.of("not enough traffic"));
    static final Verdict ROLLBACK = new Verdict(Decision.ROLLBACK, List.of("error rate 9.00% vs 1.00%"));

    @Test
    void promotions_walk_the_steps_and_stop_at_100() {
        RolloutController rollout = new RolloutController(List.of(1, 5, 25, 50, 100));
        assertEquals(0, rollout.percent());
        assertEquals(1, rollout.apply(PROMOTE));
        assertEquals(5, rollout.apply(PROMOTE));
        assertEquals(5, rollout.apply(HOLD));
        assertEquals(25, rollout.apply(PROMOTE));
        assertEquals(50, rollout.apply(PROMOTE));
        assertFalse(rollout.finished());
        assertEquals(100, rollout.apply(PROMOTE));
        assertTrue(rollout.finished());
        assertEquals(100, rollout.apply(PROMOTE));
    }

    @Test
    void a_rollback_goes_to_zero_and_blocks_promotion_until_reset() {
        RolloutController rollout = new RolloutController(List.of(10, 100));
        rollout.apply(PROMOTE);
        assertEquals(0, rollout.apply(ROLLBACK));
        assertThrows(IllegalStateException.class, () -> rollout.apply(PROMOTE));
        assertEquals(0, rollout.apply(HOLD));
        rollout.reset();
        assertEquals(10, rollout.apply(PROMOTE));
    }

    @Test
    void the_plan_must_make_sense() {
        assertThrows(IllegalArgumentException.class, () -> new RolloutController(List.of()));
        assertThrows(IllegalArgumentException.class, () -> new RolloutController(List.of(5, 50)));
        assertThrows(IllegalArgumentException.class, () -> new RolloutController(List.of(5, 5, 100)));
        assertThrows(IllegalArgumentException.class, () -> new RolloutController(List.of(50, 10, 100)));
        assertThrows(IllegalArgumentException.class, () -> new RolloutController(List.of(0, 100)));
        assertThrows(IllegalArgumentException.class, () -> new RolloutController(List.of(50, 150, 100)));
    }

    @Test
    void the_controller_keeps_its_own_plan() {
        List<Integer> steps = new ArrayList<>(List.of(50, 100));
        RolloutController rollout = new RolloutController(steps);
        steps.set(0, 99);
        assertEquals(50, rollout.apply(PROMOTE));
    }
}
