package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import org.junit.jupiter.api.Test;

class ArticlesApiTest {
    @Test
    void reads_an_article() {
        var api = new ArticlesApi();
        api.seed(1, "Status codes");
        assertEquals(new Response(200, Map.of("ETag", "\"v1\""), "Status codes"),
                api.handle(Request.of(Method.GET, "/articles/1", "reader")));
    }

    @Test
    void asks_for_credentials() {
        assertEquals(new Response(401, Map.of("WWW-Authenticate", "Bearer"), ""),
                new ArticlesApi().handle(Request.of(Method.GET, "/articles", null)));
    }
}
