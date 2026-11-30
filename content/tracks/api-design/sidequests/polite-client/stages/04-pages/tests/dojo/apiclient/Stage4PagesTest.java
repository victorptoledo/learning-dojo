package dojo.apiclient;

import static dojo.apiclient.Fakes.withBody;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.apiclient.Fakes.ScriptedTransport;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.api.Test;

class Stage4PagesTest {

    private static final String BASE = "https://api.example.com/v2/events?limit=2";

    @ParameterizedTest
    @CsvSource(delimiter = '|', value = {
        "<https://api.example.com/v2/events?cursor=abc>; rel=\"next\"|https://api.example.com/v2/events?cursor=abc",
        "<https://x.test/1>; rel=\"prev\", <https://x.test/3>; rel=\"next\"|https://x.test/3",
        "<https://x.test/3>; rel=\"next last\"|https://x.test/3",
        "<https://x.test/3>; REL=NEXT|https://x.test/3",
        "<https://x.test/3> ; title=\"Next page\" ; rel=next|https://x.test/3",
        "</v2/events?cursor=def>; rel=\"next\"|https://api.example.com/v2/events?cursor=def",
    })
    void theNextLinkIsFoundAndResolved(String header, String expected) {
        assertEquals(Optional.of(expected), Pages.next(header, BASE));
    }

    @ParameterizedTest
    @CsvSource(delimiter = '|', value = {
        "<https://x.test/1>; rel=\"prev\"",
        "<https://x.test/9>; rel=\"nextpage\"",
        "<https://x.test/9>; title=\"next\"",
        "garbage",
    })
    void noNextLinkIsEmpty(String header) {
        assertEquals(Optional.empty(), Pages.next(header, BASE));
    }

    @Test
    void everyPageIsFetchedUntilThereIsNoNext() {
        ScriptedTransport server = new ScriptedTransport()
                .then(withBody(200, "[1,2]", "Link", "</v2/events?cursor=2>; rel=\"next\""))
                .then(withBody(200, "[3,4]", "link", "</v2/events?cursor=4>; rel=\"next\", </v2/events>; rel=\"first\""))
                .then(withBody(200, "[5]", "Link", "</v2/events>; rel=\"first\""));
        assertEquals(List.of("[1,2]", "[3,4]", "[5]"), Pages.all(server, BASE, 10));
        assertEquals(List.of(BASE, "https://api.example.com/v2/events?cursor=2", "https://api.example.com/v2/events?cursor=4"),
                server.requests.stream().map(Request::uri).toList());
    }

    @Test
    void aSinglePageWithoutLinkIsOnePage() {
        ScriptedTransport server = new ScriptedTransport().then(withBody(200, "[]"));
        assertEquals(List.of("[]"), Pages.all(server, BASE, 10));
    }

    @Test
    void theLimitStopsTheWalkWithoutAnError() {
        ScriptedTransport server = new ScriptedTransport()
                .then(withBody(200, "a", "Link", "<https://x.test/2>; rel=next"))
                .then(withBody(200, "b", "Link", "<https://x.test/3>; rel=next"));
        assertEquals(List.of("a", "b"), Pages.all(server, "https://x.test/1", 2));
        assertEquals(2, server.requests.size());
    }

    @Test
    void aServerThatLinksBackIsCaught() {
        ScriptedTransport server = new ScriptedTransport()
                .then(withBody(200, "a", "Link", "<https://x.test/2>; rel=next"))
                .then(withBody(200, "b", "Link", "<https://x.test/1>; rel=next"));
        IllegalStateException loop = assertThrows(IllegalStateException.class,
                () -> Pages.all(server, "https://x.test/1", 10));
        assertEquals("pagination loop at https://x.test/1", loop.getMessage());
        assertEquals(2, server.requests.size());
    }

    @Test
    void aFailedPageStopsTheWalk() {
        ScriptedTransport server = new ScriptedTransport()
                .then(withBody(200, "a", "Link", "<https://x.test/2>; rel=next"))
                .then(withBody(500, "oops"));
        IllegalStateException failed = assertThrows(IllegalStateException.class,
                () -> Pages.all(server, "https://x.test/1", 10));
        assertEquals("page 2 failed with 500", failed.getMessage());
    }

    @Test
    void aLimitBelowOneIsAMistake() {
        assertThrows(IllegalArgumentException.class, () -> Pages.all(new ScriptedTransport(), BASE, 0));
    }

    @Test
    void theWalkGoesThroughTheWholeClient() {
        ScriptedTransport server = new ScriptedTransport()
                .then(Fakes.response(503))
                .then(withBody(200, "a", "Link", "<https://x.test/2>; rel=next", "Cache-Control", "max-age=60"))
                .then(withBody(200, "b"));
        Transport client = new RetryingClient(new CachingClient(server, new Fakes.TestClock()),
                new Fakes.TestClock(), duration -> { }, new Fakes.HighestRandom());
        assertEquals(List.of("a", "b"), Pages.all(client, "https://x.test/1", 5));
        assertEquals(List.of("a"), Pages.all(client, "https://x.test/1", 1), "the first page should come from the cache");
        assertEquals(3, server.requests.size());
    }
}
