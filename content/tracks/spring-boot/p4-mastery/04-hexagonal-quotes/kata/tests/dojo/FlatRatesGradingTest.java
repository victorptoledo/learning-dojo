package dojo;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

/** The same application with the optional flat-rate carrier switched on by configuration alone. */
@SpringBootTest(properties = {"quotes.flat.enabled=true", "quotes.flat.price-cents=1500"})
@AutoConfigureMockMvc
class FlatRatesGradingTest {
    @Autowired
    MockMvc mvc;

    @Test
    void the_flat_carrier_joins_when_switched_on() throws Exception {
        mvc.perform(post("/quotes").contentType(MediaType.APPLICATION_JSON).content("{\"weightGrams\": 9000, \"zone\": \"domestic\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.carrier").value("flat")).andExpect(jsonPath("$.priceCents").value(1_500));
        mvc.perform(get("/actuator/health/readiness"))
                .andExpect(jsonPath("$.components.carriers.details.count").value(3));
    }
}
