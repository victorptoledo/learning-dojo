package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class GardenGradingTest {
    private static final List<Planting> LOG = List.of(
            new Planting("tomato", 2), new Planting("mint", 40), new Planting("basil", 2),
            new Planting("mint", 1), new Planting("mint", 7), new Planting("mint", 40),
            new Planting("tomato", 1), new Planting("basil", 33), new Planting("mint", 33));

    @Test
    void plants_and_beds_are_in_order() {
        var beds = Garden.bedsByPlant(LOG);
        assertEquals(List.of("basil", "mint", "tomato"), new ArrayList<>(beds.keySet()));
        assertEquals(List.of(1, 7, 33, 40), new ArrayList<>(beds.get("mint")));
    }

    @Test
    void an_empty_garden() {
        assertEquals(0, Garden.bedsByPlant(List.of()).size());
        assertEquals(List.of(), Garden.sharedBeds(List.of()));
        assertEquals(List.of(), Garden.mostSpread(List.of(), 3));
    }

    @Test
    void the_map_and_its_sets_cannot_be_changed() {
        var beds = Garden.bedsByPlant(LOG);
        assertThrows(UnsupportedOperationException.class, () -> beds.remove("mint"));
        var mint = beds.get("mint");
        assertThrows(UnsupportedOperationException.class, () -> mint.add(99));
    }

    @Test
    void shared_beds_have_different_plants() {
        assertEquals(List.of(1, 2, 33), Garden.sharedBeds(LOG));
        var twice = List.of(new Planting("mint", 4), new Planting("mint", 4));
        assertEquals(List.of(), Garden.sharedBeds(twice));
    }

    @Test
    void shared_beds_cannot_be_changed() {
        var shared = Garden.sharedBeds(LOG);
        assertThrows(UnsupportedOperationException.class, () -> shared.add(99));
    }

    @Test
    void most_spread_first_then_by_name() {
        assertEquals(List.of("mint", "basil", "tomato"), Garden.mostSpread(LOG, 3));
        assertEquals(List.of("mint"), Garden.mostSpread(LOG, 1));
    }

    @Test
    void most_spread_with_odd_limits() {
        assertEquals(3, Garden.mostSpread(LOG, 10).size());
        assertEquals(List.of(), Garden.mostSpread(LOG, 0));
    }
}
