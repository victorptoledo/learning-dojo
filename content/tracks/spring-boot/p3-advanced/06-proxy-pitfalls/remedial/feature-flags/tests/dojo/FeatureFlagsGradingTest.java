package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.function.Executable;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;

@SpringBootTest
class FeatureFlagsGradingTest {
    /** A bean that only the tests know. */
    static class Door {
        int opened;

        @Feature("door")
        public void open() {
            opened++;
        }

        public int count() {
            return opened;
        }
    }

    @TestConfiguration
    static class Beans {
        @Bean
        Door door() {
            return new Door();
        }
    }

    @Autowired
    Flags flags;

    @Autowired
    Chat chat;

    @Autowired
    Reports reports;

    @Autowired
    Door door;

    static void off(String flag, Executable call) {
        assertEquals("feature " + flag + " is off", assertThrows(FeatureOffException.class, call).getMessage());
    }

    @Test
    void a_method_that_is_off_does_not_run() {
        flags.set();
        int before = door.count();
        off("door", () -> door.open());
        assertEquals(before, door.count());
        flags.set("door");
        door.open();
        assertEquals(before + 1, door.count());
    }

    @Test
    void the_annotation_of_the_class_counts_for_its_methods() {
        flags.set();
        off("chat", () -> chat.say("hi"));
        flags.set("chat");
        assertEquals("said hi", chat.say("hi"));
    }

    @Test
    void the_annotation_of_the_method_wins() {
        flags.set("chat");
        off("chat-video", () -> chat.call());
        flags.set("chat-video");
        assertEquals("calling", chat.call());
    }

    @Test
    void a_call_from_inside_is_checked_too() {
        flags.set();
        off("export", () -> reports.weekly());
        off("export", () -> reports.export("may"));
        flags.set("export");
        assertEquals("weekly: week.csv", reports.weekly());
        assertEquals("may.csv", reports.export("may"));
    }

    @Test
    void a_method_without_a_feature_always_runs() {
        flags.set();
        assertEquals("Reports", reports.title());
        off("export", () -> reports.export("may"));
    }
}
