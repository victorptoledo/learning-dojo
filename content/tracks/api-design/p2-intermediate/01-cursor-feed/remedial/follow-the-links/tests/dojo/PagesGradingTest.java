package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import org.junit.jupiter.api.Test;

class PagesGradingTest {
    static final String BASE = "https://api.example/songs";

    @Test
    void several_links() {
        assertEquals(Map.of("next", "/b?x=1", "first", "/a"), LinkHeader.parse("</b?x=1>; rel=\"next\", </a>; rel=\"first\""));
        assertEquals(Map.of("next", "/b", "first", "/a", "prev", "/a"), LinkHeader.parse("</b>;rel=next,</a>  ;  rel=\"first prev\""));
        assertEquals(Map.of(), LinkHeader.parse(null));
        assertEquals(Map.of(), LinkHeader.parse(""));
    }

    @Test
    void commas_in_strange_places() {
        assertEquals(Map.of("next", "/s?ids=1,2;3", "last", "/z"),
                LinkHeader.parse("</s?ids=1,2;3>; title=\"a, b; rel=x\"; rel=\"next\", </z>; rel=\"last\""));
    }

    @Test
    void names_without_case_and_other_parameters() {
        assertEquals(Map.of("next", "/b"), LinkHeader.parse("</b>; REL=\"Next\"; type=\"text/html\""));
        assertEquals(Map.of("next", "/b"), LinkHeader.parse("</a>; title=\"no relation\", </b>; rel=next, </c>; rel=next"));
    }

    @Test
    void relative_addresses_and_empty_pages() {
        Map<String, Page> server = Map.of(
                BASE, new Page(List.of("a"), "<songs?p=2>; rel=next"),
                BASE + "?p=2", new Page(List.of(), "</archive/songs?p=3>; rel=next"),
                "https://api.example/archive/songs?p=3", new Page(List.of("b"), "<songs?p=4>; rel=next"),
                "https://api.example/archive/songs?p=4", new Page(List.of("c"), "</songs>; rel=first"));
        assertEquals(List.of("a", "b", "c"), Pages.all(BASE, server::get, 4));
    }

    @Test
    void a_loop_is_found_at_once() {
        List<String> asked = new ArrayList<>();
        Function<String, Page> server = address -> {
            asked.add(address);
            return new Page(List.of("x"), address.endsWith("2") ? "</songs>; rel=next" : "</songs?p=2>; rel=next");
        };
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            var e = assertThrows(IllegalStateException.class, () -> Pages.all(BASE, server, 1_000));
            assertEquals("loop at " + BASE, e.getMessage());
        });
        assertEquals(2, asked.size());
    }

    @Test
    void not_more_pages_than_wanted() {
        int[] asked = {0};
        Function<String, Page> endless = address -> new Page(List.of("x"), "</songs?p=" + ++asked[0] + ">; rel=next");
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            var e = assertThrows(IllegalStateException.class, () -> Pages.all(BASE, endless, 5));
            assertEquals("more than 5 pages", e.getMessage());
        });
        assertEquals(5, asked[0]);
    }
}
