package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class ThermometerTest {
    @Test
    void water_boils() {
        assertEquals(100.0, new ProbeAdapter(new FahrenheitProbe(2120)).celsius(), 1e-9);
    }
}
