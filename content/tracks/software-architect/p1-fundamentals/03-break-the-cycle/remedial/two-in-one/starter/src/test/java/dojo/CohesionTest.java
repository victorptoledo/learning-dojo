package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class CohesionTest {
    @Test
    void users_and_invoices() {
        var methods = List.of(new Method("addUser", Set.of("names", "mails"), Set.of()), new Method("invoice", Set.of("taxRate"), Set.of("round")),
                new Method("sendMail", Set.of("mails"), Set.of()), new Method("round", Set.of(), Set.of()));
        assertEquals("split into 2: [addUser, sendMail] with mails, names; [invoice, round] with taxRate", Cohesion.advice(methods).orElseThrow());
    }
}
