package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class FareTest {
    @Test
    void an_adult_in_one_zone() {
        assertEquals(LegacyFare.calc(1, false, 1, false), Fare.of(new Ride(Passenger.ADULT, 1, false, false)));
    }
}
