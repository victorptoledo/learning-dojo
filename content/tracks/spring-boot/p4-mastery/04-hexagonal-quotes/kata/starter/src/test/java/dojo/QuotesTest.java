package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import dojo.quotes.adapters.TableRates;
import dojo.quotes.domain.Parcel;
import dojo.quotes.domain.Quote;
import dojo.quotes.domain.QuoteService;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class QuotesTest {
    @Autowired
    MockMvc mvc;

    @Test
    void the_domain_picks_the_cheapest_carrier_without_spring() {
        QuoteService quotes = new QuoteService(List.of(
                new TableRates("post", 500, 200, 20_000, Set.of("domestic")),
                new TableRates("swift", 900, 100, 30_000, Set.of("domestic"))));
        assertEquals(new Quote("swift", 1_800), quotes.cheapest(new Parcel(9_000, "domestic")));
    }

    @Test
    void a_light_domestic_parcel_goes_by_post() throws Exception {
        mvc.perform(post("/quotes").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"weightGrams\": 2500, \"zone\": \"domestic\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.carrier").value("post"))
                .andExpect(jsonPath("$.priceCents").value(1_100));
    }
}
