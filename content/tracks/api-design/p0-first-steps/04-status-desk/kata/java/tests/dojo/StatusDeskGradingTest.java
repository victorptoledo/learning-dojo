package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.EnumSet;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class StatusDeskGradingTest {
    private static final String COLLECTION_ALLOW = "GET, HEAD, POST, OPTIONS";
    private static final String ITEM_ALLOW = "GET, HEAD, PUT, PATCH, DELETE, OPTIONS";

    private ArticlesApi api;

    @BeforeEach
    void seed() {
        api = new ArticlesApi();
        api.seed(1, "Status codes");
        api.seed(2, "Idempotency");
    }

    private Response send(Method method, String path, String token) {
        return api.handle(Request.of(method, path, token));
    }

    private Response send(Method method, String path, String token, String body) {
        return api.handle(Request.of(method, path, token).withBody(body));
    }

    // ---- methods ------------------------------------------------------------------------

    @Test
    void safe_methods() {
        for (var method : Method.values()) {
            assertEquals(EnumSet.of(Method.GET, Method.HEAD, Method.OPTIONS).contains(method), Methods.isSafe(method),
                    method.name());
        }
    }

    @Test
    void idempotent_methods() {
        for (var method : Method.values()) {
            assertEquals(!EnumSet.of(Method.POST, Method.PATCH).contains(method), Methods.isIdempotent(method),
                    method.name());
        }
    }

    @Test
    void retries_need_idempotency_or_a_key() {
        assertTrue(Methods.mayRetry(Method.PUT, false));
        assertTrue(Methods.mayRetry(Method.DELETE, false));
        assertFalse(Methods.mayRetry(Method.POST, false));
        assertTrue(Methods.mayRetry(Method.POST, true));
        assertFalse(Methods.mayRetry(Method.PATCH, false));
    }

    // ---- routing and authentication ------------------------------------------------------

    @ParameterizedTest
    @ValueSource(strings = {"/books", "/articles/", "/articles/abc", "/articles/0", "/articles/1/comments"})
    void unknown_paths_are_404_before_anything_else(String path) {
        assertEquals(Response.of(404), send(Method.GET, path, null));
    }

    @Test
    void missing_or_unknown_tokens_are_401_with_a_challenge() {
        var challenge = new Response(401, Map.of("WWW-Authenticate", "Bearer"), "");
        assertEquals(challenge, send(Method.GET, "/articles/1", null));
        assertEquals(challenge, send(Method.DELETE, "/articles", "admin"));
    }

    // ---- reads --------------------------------------------------------------------------

    @Test
    void lists_ids_in_order_and_head_has_no_body() {
        api.seed(10, "Caching");
        assertEquals(new Response(200, Map.of(), "1,2,10"), send(Method.GET, "/articles", "reader"));
        assertEquals(new Response(200, Map.of(), ""), send(Method.HEAD, "/articles", "reader"));
    }

    @Test
    void an_item_has_an_etag_and_head_has_no_body() {
        assertEquals(new Response(200, Map.of("ETag", "\"v1\""), "Idempotency"), send(Method.GET, "/articles/2", "writer"));
        assertEquals(new Response(200, Map.of("ETag", "\"v1\""), ""), send(Method.HEAD, "/articles/2", "reader"));
    }

    @Test
    void a_missing_item_is_404() {
        assertEquals(Response.of(404), send(Method.GET, "/articles/7", "reader"));
        assertEquals(Response.of(404), send(Method.PATCH, "/articles/7", "writer", "x"));
    }

    @Test
    void options_lists_the_methods() {
        assertEquals(new Response(204, Map.of("Allow", COLLECTION_ALLOW), ""), send(Method.OPTIONS, "/articles", "reader"));
        assertEquals(new Response(204, Map.of("Allow", ITEM_ALLOW), ""), send(Method.OPTIONS, "/articles/9", "reader"));
    }

    // ---- method not allowed and forbidden ------------------------------------------------

    @Test
    void a_method_the_resource_does_not_support_is_405_with_allow() {
        assertEquals(new Response(405, Map.of("Allow", COLLECTION_ALLOW), ""), send(Method.DELETE, "/articles", "writer"));
        assertEquals(new Response(405, Map.of("Allow", ITEM_ALLOW), ""), send(Method.POST, "/articles/1", "reader"));
    }

    @Test
    void readers_may_not_write() {
        assertEquals(Response.of(403), send(Method.POST, "/articles", "reader", "New"));
        assertEquals(Response.of(403), send(Method.DELETE, "/articles/1", "reader"));
        assertEquals(Response.of(403), send(Method.DELETE, "/articles/99", "reader"));
    }

    // ---- writes -------------------------------------------------------------------------

    @Test
    void post_creates_with_location() {
        assertEquals(new Response(201, Map.of("Location", "/articles/3", "ETag", "\"v1\""), "Pagination"),
                send(Method.POST, "/articles", "writer", "  Pagination "));
        assertEquals("Pagination", send(Method.GET, "/articles/3", "reader").body());
    }

    @Test
    void post_is_not_idempotent() {
        send(Method.POST, "/articles", "writer", "Pagination");
        assertEquals(409, send(Method.POST, "/articles", "writer", "PAGINATION").status());
        assertEquals("1,2,3", send(Method.GET, "/articles", "reader").body());
    }

    @Test
    void invalid_titles_are_422_and_create_nothing() {
        for (var title : new String[] {null, "", "   ", "x".repeat(81)}) {
            assertEquals(Response.of(422), send(Method.POST, "/articles", "writer", title));
        }
        assertEquals(201, send(Method.POST, "/articles", "writer", "x".repeat(80)).status());
        assertEquals("1,2,3", send(Method.GET, "/articles", "reader").body());
    }

    @Test
    void put_replaces_and_bumps_the_version() {
        assertEquals(new Response(200, Map.of("ETag", "\"v2\""), "Status codes, revised"),
                send(Method.PUT, "/articles/1", "writer", "Status codes, revised"));
        assertEquals(new Response(200, Map.of("ETag", "\"v2\""), "Status codes, revised"),
                send(Method.GET, "/articles/1", "reader"));
    }

    @Test
    void put_on_a_missing_item_creates_it() {
        assertEquals(new Response(201, Map.of("Location", "/articles/40", "ETag", "\"v1\""), "Webhooks"),
                send(Method.PUT, "/articles/40", "writer", "Webhooks"));
        assertEquals(new Response(201, Map.of("Location", "/articles/41", "ETag", "\"v1\""), "Versioning"),
                send(Method.POST, "/articles", "writer", "Versioning"));
    }

    @Test
    void an_article_may_keep_its_own_title_but_not_take_another() {
        assertEquals(200, send(Method.PATCH, "/articles/2", "writer", "idempotency").status());
        assertEquals(Response.of(409), send(Method.PUT, "/articles/2", "writer", "Status Codes"));
        assertEquals(Response.of(422), send(Method.PUT, "/articles/2", "writer", " "));
    }

    @Test
    void delete_is_204_then_404() {
        assertEquals(Response.of(204), send(Method.DELETE, "/articles/2", "writer"));
        assertEquals(Response.of(404), send(Method.GET, "/articles/2", "reader"));
        assertEquals(Response.of(404), send(Method.DELETE, "/articles/2", "writer"));
    }

    // ---- preconditions ------------------------------------------------------------------

    @Test
    void a_stale_if_match_is_412_and_changes_nothing() {
        send(Method.PUT, "/articles/1", "writer", "Second version");
        var stale = Request.of(Method.PUT, "/articles/1", "writer").withBody("Lost update").ifMatch("\"v1\"");
        assertEquals(Response.of(412), api.handle(stale));
        assertEquals("Second version", send(Method.GET, "/articles/1", "reader").body());
        var fresh = Request.of(Method.PATCH, "/articles/1", "writer").withBody("Third version").ifMatch("\"v2\"");
        assertEquals(new Response(200, Map.of("ETag", "\"v3\""), "Third version"), api.handle(fresh));
    }

    @Test
    void if_match_guards_deletes_and_creations() {
        assertEquals(Response.of(412),
                api.handle(Request.of(Method.DELETE, "/articles/1", "writer").ifMatch("\"v9\"")));
        assertEquals(Response.of(412),
                api.handle(Request.of(Method.PUT, "/articles/50", "writer").withBody("New").ifMatch("\"v1\"")));
        assertEquals(Response.of(404),
                api.handle(Request.of(Method.PATCH, "/articles/50", "writer").withBody("New").ifMatch("\"v1\"")));
        assertEquals(Response.of(204),
                api.handle(Request.of(Method.DELETE, "/articles/1", "writer").ifMatch("\"v1\"")));
    }
}
