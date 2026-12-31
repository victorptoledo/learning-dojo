package dojo;

import java.time.LocalDate;
import java.util.List;
import org.springframework.data.domain.Limit;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ConcertRepository extends JpaRepository<Concert, Long> {
    // todo: replace the four default methods with real queries

    default List<Concert> findByCityIgnoreCaseAndDayGreaterThanEqualOrderByDay(String city, LocalDate day) {
        throw new UnsupportedOperationException("todo: the name is the query");
    }

    default List<Concert> cheapest(long maxCents, Limit limit) {
        throw new UnsupportedOperationException("todo cheapest");
    }

    default List<CityCount> countByCity() {
        throw new UnsupportedOperationException("todo countByCity");
    }

    default int raisePrices(String band, long cents) {
        throw new UnsupportedOperationException("todo raisePrices");
    }
}
