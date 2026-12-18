package dojo.guard;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage3C4Test {

    static C4Model shop() {
        C4Model m = new C4Model();
        m.person("customer", "Customer", "Buys books online");
        m.person("clerk", "Clerk", "Packs orders");
        m.system("shop", "Book shop", "Sells books", false);
        m.system("pay", "Payments", "Card payments provider", true);
        m.system("mail", "Mailer", "Sends e-mail", true);
        m.container("web", "shop", "Web app", "React", "The shop in the browser");
        m.container("api", "shop", "API", "Java, Spring Boot", "Orders and catalogue");
        m.container("db", "shop", "Database", "PostgreSQL", "Orders and books");
        m.relate("customer", "web", "Browses and orders", "HTTPS");
        m.relate("web", "api", "Calls", "JSON/HTTPS");
        m.relate("api", "db", "Reads and writes", "JDBC");
        m.relate("api", "pay", "Charges cards", "HTTPS");
        m.relate("api", "mail", "Sends confirmations", "SMTP");
        m.relate("api", "pay", "Refunds", "HTTPS");
        m.relate("mail", "customer", "Sends e-mail to", "");
        return m;
    }

    @Test
    void theContextViewLiftsContainersToTheirSystem() {
        assertEquals(List.of(
                "Person(customer, \"Customer\")",
                "System(shop, \"Book shop\")",
                "System_Ext(pay, \"Payments\")",
                "System_Ext(mail, \"Mailer\")",
                "Rel(customer, shop, \"Browses and orders\")",
                "Rel(shop, pay, \"Charges cards; Refunds\")",
                "Rel(shop, mail, \"Sends confirmations\")"), shop().contextView("shop"));
    }

    @Test
    void theContainerViewShowsInsideTheBoundary() {
        assertEquals(List.of(
                "System_Boundary(shop, \"Book shop\")",
                "Person(customer, \"Customer\")",
                "System_Ext(pay, \"Payments\")",
                "System_Ext(mail, \"Mailer\")",
                "Container(web, \"Web app\", \"React\")",
                "Container(api, \"API\", \"Java, Spring Boot\")",
                "Container(db, \"Database\", \"PostgreSQL\")",
                "Rel(customer, web, \"Browses and orders\", \"HTTPS\")",
                "Rel(web, api, \"Calls\", \"JSON/HTTPS\")",
                "Rel(api, db, \"Reads and writes\", \"JDBC\")",
                "Rel(api, pay, \"Charges cards\", \"HTTPS\")",
                "Rel(api, mail, \"Sends confirmations\", \"SMTP\")",
                "Rel(api, pay, \"Refunds\", \"HTTPS\")"), shop().containerView("shop"));
    }

    @Test
    void aGoodModelHasNoProblems() {
        assertEquals(List.of(), shop().validate());
    }

    @Test
    void theNotationRulesAreChecked() {
        C4Model m = new C4Model();
        m.person("u", "User", "");
        m.system("s", "System", "Does things", false);
        m.container("a", "s", "A", "", "First");
        m.container("b", "s", "B", "Go", "Second");
        m.relate("u", "a", "", "");
        m.relate("a", "b", "Calls", "");
        assertEquals(List.of("u has no description", "a has no technology", "u -> a has no description", "a -> b has no technology"),
                m.validate());
    }

    @Test
    void theModelRefusesNonsense() {
        C4Model m = shop();
        assertThrows(IllegalArgumentException.class, () -> m.person("shop", "Again", "x"));
        assertThrows(IllegalArgumentException.class, () -> m.container("x", "customer", "X", "Go", "x"));
        assertThrows(IllegalArgumentException.class, () -> m.container("x", "web", "X", "Go", "x"));
        assertThrows(IllegalArgumentException.class, () -> m.relate("api", "nowhere", "x", "y"));
    }
}
