package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class TollTest {
    @Test
    void a_car_with_one_person() {
        assertEquals(250, Toll.cents(new Vehicle.Car(1)));
    }
}
