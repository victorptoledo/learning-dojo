package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Set;
import org.junit.jupiter.api.Test;

class LinksTest {
    @Test
    void the_owner_of_a_reserved_ticket() {
        var links = Links.of(new Ticket("t1", "ada", Ticket.State.RESERVED), new User("ada", false));
        assertEquals(Set.of("self", "pay", "cancel"), links.keySet());
        assertEquals(new Link("PUT", "/tickets/t1/payment"), links.get("pay"));
    }
}
