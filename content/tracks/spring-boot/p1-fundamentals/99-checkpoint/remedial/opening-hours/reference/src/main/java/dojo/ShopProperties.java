package dojo;

import java.time.DayOfWeek;
import java.time.LocalTime;
import java.util.Set;
import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties("shop")
public record ShopProperties(LocalTime opens, LocalTime closes, Set<DayOfWeek> closedOn) {
    public ShopProperties {
        closedOn = closedOn == null ? Set.of() : Set.copyOf(closedOn);
        if (opens == null || closes == null || !closes.isAfter(opens)) {
            throw new IllegalArgumentException("shop.closes must be after shop.opens");
        }
    }
}
