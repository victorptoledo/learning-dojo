package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class GateTest {
    @Test
    void pay_and_go() {
        GateState paid = new GateState.Locked(0).coin();
        assertEquals("green x1", Gate.light(paid));
        assertEquals(new GateState.Locked(0), paid.push());
    }
}
