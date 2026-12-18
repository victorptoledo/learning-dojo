package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.quotes.adapters.TableRates;
import dojo.quotes.domain.CarrierRates;
import dojo.quotes.domain.NoCarrierAvailable;
import dojo.quotes.domain.Parcel;
import dojo.quotes.domain.Quote;
import dojo.quotes.domain.QuoteService;
import java.util.ArrayList;
import java.util.List;
import java.util.OptionalLong;
import java.util.Set;
import org.junit.jupiter.api.Test;

/** The domain and the table adapter, tested as plain Java. */
class DomainGradingTest {
    static CarrierRates fixed(String name, long price) {
        return new CarrierRates() {
            public String name() { return name; }
            public OptionalLong priceCents(Parcel parcel) { return OptionalLong.of(price); }
        };
    }

    static CarrierRates refusing(String name) {
        return new CarrierRates() {
            public String name() { return name; }
            public OptionalLong priceCents(Parcel parcel) { return OptionalLong.empty(); }
        };
    }

    @Test
    void the_cheapest_wins_whatever_the_order() {
        Parcel parcel = new Parcel(1_000, "domestic");
        assertEquals(new Quote("b", 300), new QuoteService(List.of(fixed("a", 700), fixed("b", 300), fixed("c", 500))).cheapest(parcel));
        assertEquals(new Quote("b", 300), new QuoteService(List.of(refusing("x"), fixed("b", 300), fixed("a", 700))).cheapest(parcel));
    }

    @Test
    void a_tie_goes_to_the_name_that_comes_first() {
        Parcel parcel = new Parcel(1_000, "domestic");
        assertEquals(new Quote("alpha", 400), new QuoteService(List.of(fixed("zulu", 400), fixed("alpha", 400))).cheapest(parcel));
    }

    @Test
    void nobody_takes_it() {
        NoCarrierAvailable e = assertThrows(NoCarrierAvailable.class,
                () -> new QuoteService(List.of(refusing("x"))).cheapest(new Parcel(5_000, "mars")));
        assertTrue(e.getMessage().contains("5000 g"), e.getMessage());
        assertThrows(NoCarrierAvailable.class, () -> new QuoteService(List.of()).cheapest(new Parcel(5_000, "mars")));
    }

    @Test
    void the_service_keeps_its_own_copy_of_the_carriers() {
        List<CarrierRates> carriers = new ArrayList<>(List.of(fixed("a", 700)));
        QuoteService quotes = new QuoteService(carriers);
        carriers.add(fixed("b", 1));
        assertEquals(new Quote("a", 700), quotes.cheapest(new Parcel(10, "domestic")));
        assertEquals(1, quotes.carrierCount());
    }

    @Test
    void a_parcel_must_weigh_something() {
        assertThrows(IllegalArgumentException.class, () -> new Parcel(0, "domestic"));
        assertThrows(IllegalArgumentException.class, () -> new Parcel(-5, "domestic"));
    }

    @Test
    void table_rates_charge_every_started_kilo_up_to_the_limit_and_only_in_their_zones() {
        TableRates post = new TableRates("post", 500, 200, 20_000, Set.of("domestic", "eu"));
        assertEquals(OptionalLong.of(700), post.priceCents(new Parcel(1, "eu")));
        assertEquals(OptionalLong.of(700), post.priceCents(new Parcel(1_000, "domestic")));
        assertEquals(OptionalLong.of(900), post.priceCents(new Parcel(1_001, "domestic")));
        assertEquals(OptionalLong.of(4_500), post.priceCents(new Parcel(20_000, "domestic")));
        assertEquals(OptionalLong.empty(), post.priceCents(new Parcel(20_001, "domestic")));
        assertEquals(OptionalLong.empty(), post.priceCents(new Parcel(1_000, "world")));
    }
}
