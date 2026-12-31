package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import org.junit.jupiter.api.Test;

class ClientTest {
    @Test
    void a_new_thing_has_an_address() {
        assertEquals(new Action(Action.Kind.DONE, "/orders/7"), Client.next("POST", 201, Map.of("Location", "/orders/7")));
    }
}
