package dojo;

import java.time.Clock;
import java.time.LocalDateTime;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class OpenController {
    public record Answer(boolean open, String message) {}

    private final ShopProperties shop;
    private final Clock clock;

    public OpenController(ShopProperties shop, Clock clock) {
        this.shop = shop;
        this.clock = clock;
    }

    @GetMapping("/open")
    public Answer open() {
        LocalDateTime now = LocalDateTime.now(clock);
        boolean open = !shop.closedOn().contains(now.getDayOfWeek())
                && !now.toLocalTime().isBefore(shop.opens())
                && now.toLocalTime().isBefore(shop.closes());
        return new Answer(open, open ? "Open until " + shop.closes() : "Closed");
    }
}
