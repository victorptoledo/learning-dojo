package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.GateState.Alarm;
import dojo.GateState.Locked;
import dojo.GateState.Unlocked;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;

class GateGradingTest {
    /** c is a coin, p is a push. */
    static GateState after(String events) {
        GateState state = new Locked(0);
        for (char event : events.toCharArray()) {
            state = event == 'c' ? state.coin() : state.push();
        }
        return state;
    }

    @Test
    void the_third_push_rings() {
        assertEquals(new Locked(1), after("p"));
        assertEquals(new Locked(2), after("pp"));
        assertEquals(new Alarm(), after("ppp"));
        assertEquals(new Locked(1), after("ppcpp"), "a coin forgets the pushes");
    }

    @Test
    void coins_are_rides() {
        assertEquals(new Unlocked(3), after("ccc"));
        assertEquals(new Unlocked(1), after("cccpp"));
        assertEquals(new Locked(0), after("cccppp"));
    }

    @Test
    void only_a_reset_ends_the_alarm() {
        assertEquals(new Alarm(), after("pppcpcp"));
        assertEquals(new Locked(0), new Alarm().reset());
        assertThrows(NoSuchMethodException.class, () -> Locked.class.getMethod("reset"));
        assertThrows(NoSuchMethodException.class, () -> GateState.class.getMethod("reset"));
    }

    @Test
    void states_without_sense_do_not_exist() {
        assertEquals(new Locked(2), new Locked(2));
        for (int wrong : new int[] {-1, 3}) {
            assertThrows(IllegalArgumentException.class, () -> new Locked(wrong));
        }
        for (int wrong : new int[] {-1, 0}) {
            assertThrows(IllegalArgumentException.class, () -> new Unlocked(wrong));
        }
    }

    @Test
    void the_lamp() throws Exception {
        assertEquals("red", Gate.light(after("pp")));
        assertEquals("green x2", Gate.light(after("cc")));
        assertEquals("blinking", Gate.light(after("ppp")));
        String code = Files.readString(Path.of("src/main/java/dojo/Gate.java"));
        assertFalse(code.contains("default"), "with a default, the compiler cannot warn you about a new state");
        assertFalse(code.contains("instanceof"), "use a switch over the types");
    }
}
