package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class AcceptGradingTest {
    static final List<String> OFFERED = List.of("application/json", "text/csv", "text/html");

    static void choose(String expected, String header) {
        assertEquals(expected, Accept.choose(header, OFFERED).orElse("406"), "for " + header);
    }

    @Test
    void no_wish_at_all() {
        choose("application/json", null);
        choose("application/json", "  ");
        choose("application/json", "*/*");
        assertEquals("406", Accept.choose(null, List.of()).orElse("406"));
    }

    @Test
    void the_server_decides_a_tie() {
        choose("application/json", "text/html, application/json");
        choose("text/csv", "text/*");
        choose("text/csv", "text/html;q=0.5, text/csv;q=0.5, application/json;q=0.4");
    }

    @Test
    void the_most_exact_part_counts() {
        choose("text/html", "text/*;q=0.9, text/csv;q=0.1, application/json;q=0.2");
        choose("text/csv", "*/*;q=0.8, application/json;q=0.3, text/html;q=0.7");
        choose("text/csv", "application/*;q=0.1, */*;q=0.2");
        choose("text/html", "text/html;q=0.2, text/html;q=0.6, application/json;q=0.5");
    }

    @Test
    void zero_means_never() {
        choose("text/csv", "application/json;q=0, */*");
        choose("406", "application/json;q=0");
        choose("406", "text/*;q=0.000, application/*;q=0.0");
    }

    @Test
    void how_browsers_write_it() {
        choose("text/html", "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,*/*;q=0.8");
        choose("text/csv", "TEXT/CSV ; charset=utf-8 ; Q = 0.7 , application/json;version=2;q=0.6");
    }

    @Test
    void parts_that_make_no_sense() {
        choose("text/csv", "json, text/, */json, application/json;q=high, text/html;q=1.5, text/csv;q=0.1,,;");
        choose("406", "json");
        choose("406", ",");
        choose("406", "text/csv;q=");
        choose("406", "application/js");
    }
}
