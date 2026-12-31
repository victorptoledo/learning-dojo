package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class TrustTest {
    @Test
    void no_certificate_no_trust() {
        assertEquals(Optional.of("the chain is empty"), new Trust(Map.of()).problem(List.of(), "dojo.example", Instant.EPOCH));
    }
}
