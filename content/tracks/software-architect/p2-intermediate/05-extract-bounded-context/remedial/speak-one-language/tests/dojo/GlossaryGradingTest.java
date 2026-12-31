package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class GlossaryGradingTest {
    final Glossary glossary = new Glossary(List.of(
            new Term("sales", "customer", Set.of("client", "user")),
            new Term("sales", "order", Set.of("purchase")),
            new Term("support", "client", Set.of("customer")),
            new Term("support", "ticket", Set.of()),
            new Term("cinema", "ticket", Set.of("card", "pass")),
            new Term("cinema", "order", Set.of())));

    static void words(String name, String... words) {
        assertEquals(List.of(words), Glossary.words(name));
    }

    @Test
    void names_to_words() {
        words("ClientId", "client", "id");
        words("newHTTPClient2", "new", "http", "client", "2");
        words("MAX_USERS", "max", "users");
        words("parseURL", "parse", "url");
        words("aB", "a", "b");
        words("order", "order");
        words("X509Key", "x", "509", "key");
        words("_");
    }

    @Test
    void every_context_has_its_own_words() {
        assertEquals(List.of("UserPurchase: in sales, say customer, not user", "UserPurchase: in sales, say order, not purchase"),
                glossary.check("sales", List.of("UserPurchase", "Customer", "Ticket")));
        assertEquals(List.of("Customer: in support, say client, not customer"), glossary.check("support", List.of("UserPurchase", "Customer", "Client")));
        assertEquals(List.of(), glossary.check("billing", List.of("UserPurchase", "Customer")));
    }

    @Test
    void plurals() {
        assertEquals(List.of("findClients: in sales, say customers, not clients"), glossary.check("sales", List.of("findClients")));
        assertEquals(List.of("BoardingPass: in cinema, say ticket, not pass"), glossary.check("cinema", List.of("BoardingPass")));
    }

    @Test
    void only_whole_words() {
        assertEquals(List.of(), glossary.check("sales", List.of("Userful", "clientele", "Reuser")));
        assertEquals(List.of(), glossary.check("cinema", List.of("cardinal", "passport")));
    }

    @Test
    void one_word_in_two_contexts() {
        assertEquals("{order=[cinema, sales], ticket=[cinema, support]}", glossary.sameWord().toString());
    }

    @Test
    void contradictions() {
        assertThrows(IllegalArgumentException.class, () -> new Glossary(List.of(new Term("a", "x", Set.of("y")), new Term("a", "y", Set.of()))));
        assertThrows(IllegalArgumentException.class, () -> new Glossary(List.of(new Term("a", "x", Set.of("z")), new Term("a", "y", Set.of("z")))));
        assertThrows(IllegalArgumentException.class, () -> new Glossary(List.of(new Term("a", "x", Set.of("x")))));
        assertEquals("{x=[a, b]}", new Glossary(List.of(new Term("a", "x", Set.of("y")), new Term("b", "x", Set.of()), new Term("b", "z", Set.of("y")))).sameWord().toString());
    }
}
