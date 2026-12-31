package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class PagesTest {
    @Test
    void two_pages() {
        Map<String, Page> server = Map.of(
                "https://api.example/songs", new Page(List.of("a", "b"), "<https://api.example/songs?p=2>; rel=\"next\""),
                "https://api.example/songs?p=2", new Page(List.of("c"), null));
        assertEquals(List.of("a", "b", "c"), Pages.all("https://api.example/songs", server::get, 10));
    }
}
