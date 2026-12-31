package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import jakarta.validation.Validation;
import java.time.LocalDate;
import org.junit.jupiter.api.Test;

class StayTest {
    @Test
    void the_last_day_cannot_be_before_the_first() {
        try (var factory = Validation.buildDefaultValidatorFactory()) {
            var wrong = new StayRequest("Ada", LocalDate.of(2030, 5, 3), LocalDate.of(2030, 5, 1));
            assertEquals(1, factory.getValidator().validate(wrong).size());
        }
    }
}
