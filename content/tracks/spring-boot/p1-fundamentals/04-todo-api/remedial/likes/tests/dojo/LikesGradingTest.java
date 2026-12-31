package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class LikesGradingTest {
    @Autowired
    MockMvc mvc;

    void like(String page, String user, int status) throws Exception {
        mvc.perform(put("/pages/{page}/likes/{user}", page, user)).andExpect(status().is(status)).andExpect(content().string(""));
    }

    void expect(String page, String json) throws Exception {
        mvc.perform(get("/pages/{page}/likes", page)).andExpect(status().isOk()).andExpect(content().json(json));
    }

    @Test
    void likes_are_listed_in_order() throws Exception {
        like("order", "linus", 201);
        like("order", "ada", 201);
        expect("order", "{\"page\": \"order\", \"count\": 2, \"users\": [\"ada\", \"linus\"]}");
    }

    @Test
    void repeating_a_like_is_204_and_counts_once() throws Exception {
        like("twice", "ada", 201);
        like("twice", "ada", 204);
        expect("twice", "{\"count\": 1, \"users\": [\"ada\"]}");
    }

    @Test
    void removing_twice_is_fine_and_liking_again_is_new() throws Exception {
        like("gone", "ada", 201);
        for (int i = 0; i < 2; i++) {
            mvc.perform(delete("/pages/gone/likes/ada")).andExpect(status().isNoContent());
        }
        mvc.perform(delete("/pages/never-seen/likes/ada")).andExpect(status().isNoContent());
        expect("gone", "{\"count\": 0, \"users\": []}");
        like("gone", "ada", 201);
    }

    @Test
    void a_page_without_likes_is_empty_and_pages_do_not_mix() throws Exception {
        like("one", "ada", 201);
        expect("other", "{\"page\": \"other\", \"count\": 0, \"users\": []}");
    }

    @Test
    void many_requests_at_the_same_time_count_every_user_once() {
        LikeService service = new LikeService();
        long added = IntStream.range(0, 4000).parallel().filter(i -> service.add("busy", "user" + i % 1000)).count();
        assertEquals(1000, added);
        assertEquals(1000, service.of("busy").count());
    }

    @Test
    void the_answer_is_a_copy() {
        LikeService service = new LikeService();
        service.add("home", "ada");
        Likes before = service.of("home");
        service.add("home", "linus");
        assertEquals(List.of("ada"), before.users());
    }
}
