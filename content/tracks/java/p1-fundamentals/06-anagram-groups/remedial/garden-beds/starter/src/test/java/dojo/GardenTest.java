package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class GardenTest {
    @Test
    void groups_the_beds_of_a_plant() {
        var log = List.of(new Planting("mint", 4), new Planting("mint", 1));
        assertEquals(Map.of("mint", Set.of(1, 4)), Garden.bedsByPlant(log));
    }
}
