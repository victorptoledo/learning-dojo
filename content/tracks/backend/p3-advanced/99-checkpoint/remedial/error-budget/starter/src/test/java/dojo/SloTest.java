package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class SloTest {
    @Test
    void a_thousand_of_a_million() {
        var slo = new Slo(0.999, 30);
        assertEquals(1_000, slo.allowed(1_000_000));
        assertEquals(0.75, slo.left(new Slo.Count(1_000_000, 250)), 1e-6);
    }
}
