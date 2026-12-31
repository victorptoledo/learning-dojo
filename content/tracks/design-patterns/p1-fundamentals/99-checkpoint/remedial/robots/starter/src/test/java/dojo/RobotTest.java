package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class RobotTest {
    @Test
    void bolt_rolls_and_shouts() {
        assertEquals("Bolt rolls 5 m: HI!", new Robot("Bolt", Parts.wheels(), Parts.loud()).perform(5, "hi"));
    }
}
