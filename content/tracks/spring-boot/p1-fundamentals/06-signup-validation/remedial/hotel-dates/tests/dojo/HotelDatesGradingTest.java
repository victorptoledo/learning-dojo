package dojo;

import static org.hamcrest.Matchers.aMapWithSize;
import static org.hamcrest.Matchers.hasKey;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;

@SpringBootTest
@AutoConfigureMockMvc
class HotelDatesGradingTest {
    @Autowired
    MockMvc mvc;

    ResultActions book(String json) throws Exception {
        return mvc.perform(post("/stays").contentType(MediaType.APPLICATION_JSON).content(json));
    }

    void book(String from, String to, String field) throws Exception {
        book("{\"guest\": \"Ada\", \"from\": %s, \"to\": %s}".formatted(from, to))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.count").value(1))
                .andExpect(jsonPath("$.errors", hasKey(field)));
    }

    @Test
    void a_good_stay_is_booked() throws Exception {
        book("{\"guest\": \"Ada\", \"from\": \"2030-02-27\", \"to\": \"2030-03-02\"}")
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.nights").value(3));
    }

    @Test
    void the_error_belongs_to_the_last_day() throws Exception {
        book("{\"guest\": \"Ada\", \"from\": \"2030-05-03\", \"to\": \"2030-05-01\"}")
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.errors", aMapWithSize(1)))
                .andExpect(jsonPath("$.errors.to").value("must be after the first day"));
    }

    @Test
    void the_same_day_is_not_a_night() throws Exception {
        book("\"2030-05-03\"", "\"2030-05-03\"", "to");
    }

    @Test
    void a_missing_date_gives_one_error() throws Exception {
        book("null", "\"2030-05-03\"", "from");
        book("\"2030-05-03\"", "null", "to");
    }

    @Test
    void all_mistakes_are_reported_together() throws Exception {
        book("{\"guest\": \"  \", \"from\": \"2030-05-03\", \"to\": \"2030-05-01\"}")
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.count").value(2))
                .andExpect(jsonPath("$.errors", hasKey("guest")))
                .andExpect(jsonPath("$.errors", hasKey("to")));
        book("{}").andExpect(status().isBadRequest()).andExpect(jsonPath("$.count").value(3));
    }
}
