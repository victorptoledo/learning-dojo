package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Ticket.State;
import java.util.Map;
import org.junit.jupiter.api.Test;

class LinksGradingTest {
    static final User OWNER = new User("ada", false);
    static final User STAFF = new User("sam", true);

    static void names(String expected, State state, User user) {
        assertEquals(expected, String.join(" ", Links.of(new Ticket("t1", "ada", state), user).keySet()), state + " for " + user);
    }

    @Test
    void each_state_for_the_owner() {
        names("cancel pay self", State.RESERVED, OWNER);
        names("qr-code self", State.PAID, OWNER);
        names("self", State.CANCELED, OWNER);
        names("self", State.REFUNDED, OWNER);
    }

    @Test
    void each_state_for_others() {
        names("cancel history self", State.RESERVED, STAFF);
        names("history refund self", State.PAID, STAFF);
        names("history self", State.REFUNDED, STAFF);
        names("cancel history pay self", State.RESERVED, new User("ada", true));
        names("history qr-code refund self", State.PAID, new User("ada", true));
        names("self", State.PAID, new User("bob", false));
    }

    @Test
    void methods_and_addresses() {
        assertEquals(Map.of("self", new Link("GET", "/tickets/t1"), "refund", new Link("PUT", "/tickets/t1/refund"),
                "history", new Link("GET", "/tickets/t1/events")), Links.of(new Ticket("t1", "ada", State.PAID), STAFF));
        assertEquals(new Link("DELETE", "/tickets/t1"), Links.of(new Ticket("t1", "ada", State.RESERVED), OWNER).get("cancel"));
        assertEquals(new Link("GET", "/tickets/t1/qr-code"), Links.of(new Ticket("t1", "ada", State.PAID), OWNER).get("qr-code"));
    }

    @Test
    void ids_with_strange_letters() {
        Map<String, String> ids = Map.of("A 7/ü", "A%207%2F%C3%BC", "a-b._~", "a-b._~", "50%+?#", "50%25%2B%3F%23", "../x", "..%2Fx");
        ids.forEach((id, path) -> assertEquals("/tickets/" + path, Links.of(new Ticket(id, "ada", State.PAID), OWNER).get("self").href()));
    }

    @Test
    void the_pages_of_a_list() {
        assertEquals(Map.of("self", new Link("GET", "/t?page=2"), "first", new Link("GET", "/t?page=1"), "prev", new Link("GET", "/t?page=1"),
                "next", new Link("GET", "/t?page=3"), "last", new Link("GET", "/t?page=5")), Links.page("/t", 2, 5));
        assertEquals("first last next self", String.join(" ", Links.page("/t", 1, 5).keySet()));
        assertEquals("first last prev self", String.join(" ", Links.page("/t", 5, 5).keySet()));
        assertEquals("first last self", String.join(" ", Links.page("/t", 1, 1).keySet()));
        assertEquals("self", String.join(" ", Links.page("/t", 1, 0).keySet()));
    }
}
