package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.util.List;
import org.junit.jupiter.api.Test;

class SunsetTest {
    @Test
    void one_client_is_still_there() {
        Instant monday = Instant.parse("2030-04-01T10:00:00Z");
        var calls = List.of(new Call("shop", "/v1/orders", 200, monday), new Call("app", "/v2/orders", 200, monday));
        assertEquals(List.of(new Sunset.Usage("shop", 1, monday)), Sunset.usage(calls, 1));
        assertEquals(new Sunset.Plan(Sunset.Step.CALL_THEM, List.of("shop")), Sunset.plan(calls, 1, monday.plusSeconds(60), 30));
    }
}
