package dojo;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.Vehicle.Car;
import dojo.Vehicle.Motorbike;
import dojo.Vehicle.Truck;
import java.util.List;
import org.junit.jupiter.api.Test;

class TollGradingTest {
    private static void refused(Runnable make) {
        assertThrows(IllegalArgumentException.class, make::run);
    }

    @Test
    void a_car_has_one_to_nine_people() {
        refused(() -> new Car(0));
        refused(() -> new Car(10));
        assertDoesNotThrow(() -> new Car(9));
    }

    @Test
    void a_truck_has_axles_and_weight() {
        refused(() -> new Truck(1, 5));
        refused(() -> new Truck(2, 0));
        refused(() -> new Truck(2, -1));
        assertDoesNotThrow(() -> new Truck(2, 0.5));
    }

    @Test
    void motorbikes() {
        assertEquals(0, Toll.cents(new Motorbike(true)));
        assertEquals(100, Toll.cents(new Motorbike(false)));
    }

    @Test
    void a_full_car_is_cheaper() {
        assertEquals(250, Toll.cents(new Car(2)));
        assertEquals(150, Toll.cents(new Car(3)));
    }

    @Test
    void a_truck_pays_for_its_axles_and_weight() {
        assertEquals(800, Toll.cents(new Truck(2, 20)));
        assertEquals(3000, Toll.cents(new Truck(5, 20.1)));
    }

    @Test
    void names() {
        assertEquals("motorbike", Toll.name(new Motorbike(true)));
        assertEquals("car", Toll.name(new Car(4)));
        assertEquals("truck", Toll.name(new Truck(2, 20)));
        assertEquals("heavy truck", Toll.name(new Truck(2, 21)));
    }

    @Test
    void the_total_of_a_queue() {
        assertEquals(1200, Toll.total(List.of(new Car(1), new Car(5), new Truck(2, 3))));
        assertEquals(0, Toll.total(List.of()));
    }
}
