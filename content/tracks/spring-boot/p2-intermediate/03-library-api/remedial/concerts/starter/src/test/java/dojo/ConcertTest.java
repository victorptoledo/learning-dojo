package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;

@DataJpaTest
class ConcertTest {
    @Autowired
    ConcertRepository concerts;

    @Test
    void the_city_can_be_written_in_any_case() {
        LocalDate day = LocalDate.of(2030, 5, 1);
        concerts.save(new Concert("The Mocks", "Porto", day, 2000, false));
        assertEquals(List.of("The Mocks"), concerts.findByCityIgnoreCaseAndDayGreaterThanEqualOrderByDay("PORTO", day)
                .stream().map(Concert::getBand).toList());
    }
}
