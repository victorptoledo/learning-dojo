package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class SagaTest {
    record Booking(String name, boolean works, List<String> log) implements Step {
        @Override
        public void run() {
            if (!works) {
                throw new IllegalStateException("full");
            }
            log.add("book " + name);
        }

        @Override
        public void undo() {
            log.add("cancel " + name);
        }
    }

    @Test
    void the_hotel_is_full() {
        List<String> log = new ArrayList<>();
        var saga = new Saga(List.of(new Booking("flight", true, log), new Booking("hotel", false, log)), new ArrayList<>());
        assertEquals(new Saga.Result(Saga.State.UNDONE, "hotel", List.of()), saga.run());
        assertEquals(List.of("book flight", "cancel flight"), log);
    }
}
