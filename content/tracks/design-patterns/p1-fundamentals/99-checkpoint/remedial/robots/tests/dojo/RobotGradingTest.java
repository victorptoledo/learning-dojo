package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

class RobotGradingTest {
    @Test
    void every_motion_with_every_voice() {
        Motion[] motions = {Parts.wheels(), Parts.wings(3)};
        String[] moved = {"rolls 5 m", "flies 3 m"};
        Voice[] voices = {Parts.silent(), Parts.loud(), Parts.twice(Parts.loud())};
        String[] said = {"...", "HEY YOU!", "HEY YOU! HEY YOU!"};
        for (int m = 0; m < motions.length; m++) {
            for (int v = 0; v < voices.length; v++) {
                assertEquals("R " + moved[m] + ": " + said[v], new Robot("R", motions[m], voices[v]).perform(5, "Hey you"));
            }
        }
        assertEquals("flies 2 m", Parts.wings(3).go(2));
    }

    @Test
    void a_part_can_be_changed_without_touching_the_first_robot() {
        Robot first = new Robot("Bolt", Parts.wheels(), Parts.silent());
        Robot second = first.with(Parts.wings(10)).with(Parts.loud());
        assertEquals("Bolt rolls 5 m: ...", first.perform(5, "hi"));
        assertEquals("Bolt flies 5 m: HI!", second.perform(5, "hi"));
    }

    @Test
    void parts_that_the_factory_never_made() {
        Robot frog = new Robot("Frog", meters -> "jumps " + meters / 2 + " times", Parts.twice(words -> "ribbit"));
        assertEquals("Frog jumps 4 times: ribbit ribbit", frog.perform(8, "hello"));
    }

    @Test
    void a_missing_part_is_found_at_once() {
        assertThrows(NullPointerException.class, () -> new Robot("R", null, Parts.silent()));
        assertThrows(NullPointerException.class, () -> new Robot("R", Parts.wheels(), null));
        assertThrows(NullPointerException.class, () -> new Robot("R", Parts.wheels(), Parts.silent()).with((Voice) null));
    }
}
