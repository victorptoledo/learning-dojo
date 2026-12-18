package dojo.quotes.config;

import dojo.quotes.adapters.TableRates;
import dojo.quotes.domain.CarrierRates;
import dojo.quotes.domain.QuoteService;
import java.util.ArrayList;
import java.util.List;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** The only place that knows both the domain and the adapters: it plugs one into the other. */
@Configuration
@EnableConfigurationProperties(QuotesProperties.class)
public class QuotesConfig {
    @Bean
    QuoteService quoteService(QuotesProperties properties, ObjectProvider<CarrierRates> otherCarriers) {
        List<CarrierRates> carriers = new ArrayList<>();
        properties.carriers().forEach((name, rate) -> carriers.add(
                new TableRates(name, rate.baseCents(), rate.perKgCents(), rate.maxGrams(), rate.zones())));
        otherCarriers.orderedStream().forEach(carriers::add);
        return new QuoteService(carriers);
    }
}
