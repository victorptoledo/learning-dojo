package dojo.quotes.web;

import dojo.quotes.domain.Parcel;
import dojo.quotes.domain.Quote;
import dojo.quotes.domain.QuoteService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

/** A driving adapter: it turns HTTP into a call on the domain and knows nothing about carriers. */
@RestController
public class QuoteController {
    private final QuoteService quotes;

    public QuoteController(QuoteService quotes) {
        this.quotes = quotes;
    }

    @PostMapping("/quotes")
    public Quote quote(@Valid @RequestBody QuoteRequest request) {
        return quotes.cheapest(new Parcel(request.weightGrams(), request.zone()));
    }
}
