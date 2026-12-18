package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.hamcrest.Matchers;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.core.env.Environment;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;

/** The whole application, with the carriers in application.properties. */
@SpringBootTest
@AutoConfigureMockMvc
class ApplicationGradingTest {
    @Autowired
    MockMvc mvc;

    @Autowired
    Environment environment;

    ResultActions quote(String json) throws Exception {
        return mvc.perform(post("/quotes").contentType(MediaType.APPLICATION_JSON).content(json));
    }

    @Test
    void every_configured_carrier_competes() throws Exception {
        quote("{\"weightGrams\": 9000, \"zone\": \"domestic\"}").andExpect(status().isOk())
                .andExpect(jsonPath("$.carrier").value("swift")).andExpect(jsonPath("$.priceCents").value(1_800));
        quote("{\"weightGrams\": 4000, \"zone\": \"domestic\"}").andExpect(status().isOk())
                .andExpect(jsonPath("$.carrier").value("post")).andExpect(jsonPath("$.priceCents").value(1_300));
        quote("{\"weightGrams\": 3000, \"zone\": \"eu\"}").andExpect(status().isOk())
                .andExpect(jsonPath("$.carrier").value("post")).andExpect(jsonPath("$.priceCents").value(1_100));
    }

    @Test
    void no_carrier_is_a_422_problem() throws Exception {
        quote("{\"weightGrams\": 25000, \"zone\": \"eu\"}").andExpect(status().isUnprocessableContent())
                .andExpect(jsonPath("$.detail").value(Matchers.containsString("25000 g")));
    }

    @Test
    void a_bad_request_is_rejected_before_the_domain() throws Exception {
        quote("{\"weightGrams\": 0, \"zone\": \"domestic\"}").andExpect(status().isBadRequest());
        quote("{\"weightGrams\": 1000}").andExpect(status().isBadRequest());
    }

    @Test
    void readiness_includes_the_carriers() throws Exception {
        mvc.perform(get("/actuator/health/readiness")).andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("UP"))
                .andExpect(jsonPath("$.components.carriers.status").value("UP"))
                .andExpect(jsonPath("$.components.carriers.details.count").value(2));
    }

    @Test
    void only_health_and_info_are_exposed() throws Exception {
        mvc.perform(get("/actuator/env")).andExpect(status().isNotFound());
        mvc.perform(get("/actuator/beans")).andExpect(status().isNotFound());
        mvc.perform(get("/actuator/info")).andExpect(status().isOk());
    }

    @Test
    void shutdown_waits_for_requests_in_flight() {
        assertEquals("graceful", environment.getProperty("server.shutdown", "graceful"));
        assertEquals("20s", environment.getProperty("spring.lifecycle.timeout-per-shutdown-phase"));
    }
}
