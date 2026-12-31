package dojo;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.Locale;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class ShoutGradingTest {
    @Autowired
    MockMvc mvc;

    void expect(String url, String body) throws Exception {
        mvc.perform(get(url)).andExpect(status().isOk()).andExpect(content().string(body));
    }

    @Test
    void repeats_the_word() throws Exception {
        expect("/shout/hey?times=3", "HEY! HEY! HEY!");
        expect("/shout/Ada?times=2", "ADA! ADA!");
    }

    @Test
    void one_time_by_default() throws Exception {
        expect("/shout/dojo", "DOJO!");
        expect("/shout/dojo?times=1", "DOJO!");
    }

    @Test
    void zero_times_is_silence() throws Exception {
        expect("/shout/hey?times=0", "");
    }

    @Test
    void a_number_that_is_not_a_number_is_a_bad_request() throws Exception {
        mvc.perform(get("/shout/hey?times=2")).andExpect(status().isOk());
        mvc.perform(get("/shout/hey?times=lots")).andExpect(status().isBadRequest());
    }

    @Test
    void the_language_of_the_server_does_not_matter() throws Exception {
        Locale before = Locale.getDefault();
        try {
            Locale.setDefault(Locale.of("tr"));
            expect("/shout/hi", "HI!");
        } finally {
            Locale.setDefault(before);
        }
    }
}
