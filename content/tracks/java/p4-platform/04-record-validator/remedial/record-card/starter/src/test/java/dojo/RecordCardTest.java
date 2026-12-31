package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class RecordCardTest {
    record Trip(@Label("City") String city, @Unit("km") int distance) {}

    @Test
    void prints_a_trip() {
        assertEquals("City: Porto\ndistance: 313 km", RecordCard.print(new Trip("Porto", 313)));
    }
}
