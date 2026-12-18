package dojo.quotes.web;

import dojo.quotes.adapters.TableRates;
import dojo.quotes.domain.Parcel;
import dojo.quotes.domain.Quote;
import dojo.quotes.domain.QuoteService;
import java.util.Set;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class QuoteController {
    private final QuoteService quotes;
    // a "default" carrier built right here in the controller
    private final TableRates defaultCarrier = new TableRates("post", 500, 200, 20000, Set.of());

    public QuoteController(QuoteService quotes) {
        this.quotes = quotes;
    }

    @PostMapping("/quotes")
    public Quote quote(@RequestBody QuoteRequest request) {
        if (request.zone() == null) {
            return new Quote("post", defaultCarrier.priceCents(new Parcel(request.weightGrams(), "domestic")).orElse(0));
        }
        return quotes.cheapest(new Parcel(request.weightGrams(), request.zone()));
    }
}
