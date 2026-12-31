package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityManagerFactory;
import java.time.LocalDate;
import java.util.List;
import org.hibernate.SessionFactory;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.data.domain.Limit;

@DataJpaTest(properties = "spring.jpa.properties.hibernate.generate_statistics=true")
class ConcertGradingTest {
    @Autowired
    ConcertRepository concerts;

    @Autowired
    EntityManager entities;

    @Autowired
    EntityManagerFactory factory;

    static LocalDate may(int day) {
        return LocalDate.of(2030, 5, day);
    }

    @BeforeEach
    void data() {
        concerts.saveAll(List.of(
                new Concert("The Mocks", "Porto", may(20), 3000, false),
                new Concert("Null and Void", "Porto", may(3), 1500, false),
                new Concert("Deadlock", "Lisbon", may(4), 1500, false),
                new Concert("Cache Miss", "Porto", may(9), 900, true),
                new Concert("The Mocks", "Braga", may(21), 2500, false),
                new Concert("Deadlock", "Lisbon", may(10), 4000, false),
                new Concert("Solo", "Aveiro", may(1), 1000, false)));
        concerts.flush();
        entities.clear();
    }

    static List<String> bands(List<Concert> found) {
        return found.stream().map(Concert::getBand).toList();
    }

    @Test
    void a_city_from_a_day_on() {
        assertEquals(List.of("Cache Miss", "The Mocks"),
                bands(concerts.findByCityIgnoreCaseAndDayGreaterThanEqualOrderByDay("porto", may(9))));
        assertEquals(List.of(), concerts.findByCityIgnoreCaseAndDayGreaterThanEqualOrderByDay("Porto", may(21)));
    }

    @Test
    void the_cheapest_that_still_have_tickets() {
        assertEquals(List.of("Solo", "Deadlock", "Null and Void"), bands(concerts.cheapest(1500, Limit.unlimited())));
        assertEquals(List.of("Solo", "Deadlock"), bands(concerts.cheapest(99999, Limit.of(2))));
        assertEquals(List.of(), concerts.cheapest(999, Limit.of(5)));
    }

    @Test
    void concerts_by_city() {
        assertEquals(List.of(new CityCount("Porto", 3), new CityCount("Lisbon", 2), new CityCount("Aveiro", 1), new CityCount("Braga", 1)),
                concerts.countByCity());
    }

    @Test
    void one_statement_raises_all_the_prices() {
        var statistics = factory.unwrap(SessionFactory.class).getStatistics();
        statistics.clear();
        assertEquals(2, concerts.raisePrices("Deadlock", 250));
        assertEquals(1, statistics.getPrepareStatementCount(), "one update, without loading the rows");
        assertEquals(List.of(1750L, 4250L), concerts.findAll().stream().filter(c -> c.getBand().equals("Deadlock"))
                .map(Concert::getPriceCents).sorted().toList());
        assertEquals(0, concerts.raisePrices("Nobody", 250));
    }

    @Test
    void loaded_concerts_do_not_go_stale_and_pending_changes_are_kept() {
        Concert solo = concerts.cheapest(1000, Limit.of(1)).getFirst();
        solo.setPriceCents(5000);
        assertEquals(1, concerts.raisePrices("Solo", 100));
        assertEquals(5100, concerts.findById(solo.getId()).orElseThrow().getPriceCents());
    }
}
