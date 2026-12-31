package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class TripGradingTest {
    static final LocalDate DAY = LocalDate.of(2030, 5, 1);

    static void refused(String message, Trip.Builder builder) {
        assertEquals(message, assertThrows(IllegalStateException.class, builder::build).getMessage());
    }

    @Test
    void the_steps_can_come_in_any_order() {
        Trip expected = new Trip("A", "B", DAY, List.of("C", "D"), 4);
        assertEquals(expected, Trip.builder("A", "B").on(DAY).stop("C").stop("D").seats(4).build());
        assertEquals(expected, Trip.builder("A", "B").seats(9).stop("C").seats(4).stop("D").on(DAY).build());
    }

    @Test
    void one_problem() {
        refused("day is missing", Trip.builder("A", "B"));
        refused("from and to are the same", Trip.builder("A", "A").on(DAY));
        refused("seats must be 1 to 8", Trip.builder("A", "B").on(DAY).seats(0));
        refused("seats must be 1 to 8", Trip.builder("A", "B").on(DAY).seats(9));
        refused("stop B is there twice", Trip.builder("A", "B").on(DAY).stop("B"));
        assertEquals(8, Trip.builder("A", "B").on(DAY).seats(8).build().seats());
    }

    @Test
    void all_problems_at_once() {
        refused("from and to are the same; day is missing; seats must be 1 to 8; stop A is there twice; stop C is there twice",
                Trip.builder("A", "A").seats(-1).stop("A").stop("C").stop("C"));
    }

    @Test
    void a_builder_can_go_on_and_old_trips_stay() {
        Trip.Builder builder = Trip.builder("A", "B").on(DAY).stop("C");
        Trip first = builder.build();
        Trip second = builder.stop("D").seats(2).build();
        assertEquals(new Trip("A", "B", DAY, List.of("C"), 1), first);
        assertEquals(new Trip("A", "B", DAY, List.of("C", "D"), 2), second);
    }

    @Test
    void a_trip_is_the_start_of_another_one() {
        Trip first = Trip.builder("A", "B").on(DAY).stop("C").seats(3).build();
        assertEquals(first, first.toBuilder().build());
        assertEquals(new Trip("A", "B", DAY.plusDays(1), List.of("C", "D"), 3), first.toBuilder().on(DAY.plusDays(1)).stop("D").build());
        assertEquals(List.of("C"), first.stops());
    }

    @Test
    void nobody_changes_the_stops() {
        List<String> stops = new ArrayList<>(List.of("C"));
        Trip trip = new Trip("A", "B", DAY, stops, 1);
        stops.add("D");
        assertEquals(List.of("C"), trip.stops());
        assertThrows(UnsupportedOperationException.class, () -> trip.stops().add("E"));
    }
}
