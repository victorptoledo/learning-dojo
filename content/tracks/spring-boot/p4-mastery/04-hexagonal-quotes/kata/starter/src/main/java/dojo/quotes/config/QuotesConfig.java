package dojo.quotes.config;

import dojo.quotes.adapters.TableRates;
import dojo.quotes.domain.CarrierRates;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(QuotesProperties.class)
public class QuotesConfig {
    // Only "post" is wired: every new carrier in application.properties needs a new method here.
    @Bean
    CarrierRates post(QuotesProperties properties) {
        QuotesProperties.Rate rate = properties.carriers().get("post");
        return new TableRates("post", rate.baseCents(), rate.perKgCents(), rate.maxGrams(), rate.zones());
    }
}
