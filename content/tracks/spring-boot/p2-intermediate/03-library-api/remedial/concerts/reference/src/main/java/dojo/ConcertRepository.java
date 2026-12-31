package dojo;

import java.time.LocalDate;
import java.util.List;
import org.springframework.data.domain.Limit;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;

public interface ConcertRepository extends JpaRepository<Concert, Long> {
    List<Concert> findByCityIgnoreCaseAndDayGreaterThanEqualOrderByDay(String city, LocalDate day);

    @Query("select c from Concert c where c.soldOut = false and c.priceCents <= :maxCents order by c.priceCents, c.band")
    List<Concert> cheapest(long maxCents, Limit limit);

    @Query("select new dojo.CityCount(c.city, count(c)) from Concert c group by c.city order by count(c) desc, c.city")
    List<CityCount> countByCity();

    @Modifying(clearAutomatically = true, flushAutomatically = true)
    @Query("update Concert c set c.priceCents = c.priceCents + :cents where c.band = :band")
    int raisePrices(String band, long cents);
}
