package dojo;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class ApiKeyTest {
    @Autowired
    MockMvc mvc;

    @Test
    void a_key_says_who_you_are() throws Exception {
        mvc.perform(get("/doors/7").header("X-Api-Key", "reader-key"))
                .andExpect(status().isOk()).andExpect(content().string("dashboard sees 7"));
    }
}
