package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.concurrent.Callable;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;
import org.springframework.transaction.support.TransactionTemplate;

@SpringBootTest
@AutoConfigureMockMvc
class WikiGradingTest {
    @Autowired
    MockMvc mvc;

    @Autowired
    WikiRepository pages;

    @Autowired
    TransactionTemplate transaction;

    ResultActions save(String slug, String text, long version) throws Exception {
        return mvc.perform(put("/pages/" + slug).contentType(MediaType.APPLICATION_JSON)
                .content("{\"text\": \"%s\", \"version\": %d}".formatted(text, version)));
    }

    PageView stored(String slug) {
        return pages.findById(slug).orElseThrow().view();
    }

    @Test
    void one_save_after_the_other() throws Exception {
        pages.save(new WikiPage("one", "first"));
        save("one", "second", 0).andExpect(status().isOk())
                .andExpect(jsonPath("$.slug").value("one"))
                .andExpect(jsonPath("$.text").value("second"))
                .andExpect(jsonPath("$.version").value(1));
        save("one", "third", 1).andExpect(status().isOk()).andExpect(jsonPath("$.version").value(2));
        assertEquals(new PageView("one", "third", 2), stored("one"));
    }

    @Test
    void the_second_person_gets_409_and_nothing_is_lost() throws Exception {
        pages.save(new WikiPage("two", "first"));
        save("two", "from Ada", 0).andExpect(status().isOk());
        save("two", "from Linus", 0).andExpect(status().isConflict())
                .andExpect(jsonPath("$.detail").value("somebody else changed this page"));
        assertEquals(new PageView("two", "from Ada", 1), stored("two"));
    }

    @Test
    void a_version_from_the_future_is_refused_too() throws Exception {
        pages.save(new WikiPage("future", "first"));
        save("future", "x", 7).andExpect(status().isConflict());
        assertEquals(new PageView("future", "first", 0), stored("future"));
    }

    @Test
    void an_unknown_page_is_404() throws Exception {
        save("nowhere", "x", 0).andExpect(status().isNotFound()).andExpect(jsonPath("$.detail").exists());
    }

    @Test
    void two_transactions_that_loaded_the_same_row_cannot_both_save() throws Exception {
        pages.save(new WikiPage("race", "first"));
        CyclicBarrier bothLoaded = new CyclicBarrier(2);
        Callable<Boolean> writer = () -> {
            try {
                transaction.executeWithoutResult(status -> {
                    WikiPage page = pages.findById("race").orElseThrow();
                    page.setText("from " + Thread.currentThread().getName());
                    try {
                        bothLoaded.await();
                    } catch (Exception e) {
                        throw new IllegalStateException(e);
                    }
                });
                return true;
            } catch (ObjectOptimisticLockingFailureException e) {
                return false;
            }
        };
        try (var threads = Executors.newFixedThreadPool(2)) {
            Future<Boolean> one = threads.submit(writer);
            Future<Boolean> other = threads.submit(writer);
            assertEquals(1, Stream.of(one.get(), other.get()).filter(saved -> saved).count(), "exactly one of the two saves");
        }
        assertEquals(1, stored("race").version());
    }

    @Test
    void the_service_throws_the_exception_of_spring() {
        pages.save(new WikiPage("direct", "first"));
        WikiService wiki = new WikiService(pages);
        assertThrows(ObjectOptimisticLockingFailureException.class, () -> wiki.edit("direct", new PageEdit("x", 3)));
    }
}
