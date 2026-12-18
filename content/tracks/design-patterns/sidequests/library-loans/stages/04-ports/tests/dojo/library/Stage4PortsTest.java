package dojo.library;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class Stage4PortsTest {

    @Test
    void isbnCheckDigits() {
        assertTrue(Isbn.valid10("0-306-40615-2"));
        assertTrue(Isbn.valid10("080442957X"));
        assertFalse(Isbn.valid10("0306406153"));
        assertTrue(Isbn.valid13("978-0-306-40615-7"));
        assertFalse(Isbn.valid13("9780306406158"));
        assertFalse(Isbn.valid13("97803064061"));
    }

    @Test
    void isbnConversions() {
        assertEquals("9780306406157", Isbn.toIsbn13("0-306-40615-2"));
        assertEquals("9780804429573", Isbn.toIsbn13("080442957X"));
        assertEquals(Optional.of("080442957X"), Isbn.toIsbn10("978-0-8044-2957-3"));
        assertEquals(Optional.empty(), Isbn.toIsbn10("9791000000008"));
        assertThrows(IllegalArgumentException.class, () -> Isbn.toIsbn13("0306406153"));
        assertThrows(IllegalArgumentException.class, () -> Isbn.toIsbn10("9780306406158"));
    }

    static Map<String, String> legacy(String title, String author, String price) {
        Map<String, String> record = new HashMap<>();
        record.put("TITEL", title);
        record.put("AUTOR", author);
        record.put("PREIS", price);
        return record;
    }

    final Map<String, Map<String, String>> supplier = new HashMap<>(Map.of(
            "0306406152", legacy("  Data Structures ", "Knuth, Donald", "12,50 EUR"),
            "080442957X", legacy("Patterns", "Gamma", "40 EUR"),
            "043942089X", legacy("Imported", "Doe, Jane", "9,99 USD")));
    final SupplierCatalog catalog = new SupplierCatalog(supplier::get);

    @Test
    void theAdapterTranslatesTheSuppliersModel() {
        assertEquals(Optional.of(new Catalog.Entry("9780306406157", "Data Structures", "Donald Knuth", 1250)),
                catalog.byIsbn("978-0-306-40615-7"));
        assertEquals(Optional.of(new Catalog.Entry("9780804429573", "Patterns", "Gamma", 4000)), catalog.byIsbn("9780804429573"));
        assertEquals(Optional.empty(), catalog.byIsbn("9780140449136"));
        assertEquals(Optional.empty(), catalog.byIsbn("9791000000008"));
    }

    @Test
    void theAdapterRefusesWhatItCannotTranslate() {
        assertThrows(IllegalStateException.class, () -> catalog.byIsbn("9780439420891"));
        supplier.put("0306406152", legacy("", "x", "1 EUR"));
        assertThrows(IllegalStateException.class, () -> catalog.byIsbn("9780306406157"));
        supplier.put("0306406152", legacy("T", "x", "twelve euros"));
        assertThrows(IllegalStateException.class, () -> catalog.byIsbn("9780306406157"));
    }

    static final class MemoryLoans implements LoanStore {
        final List<Loan> saved = new ArrayList<>();

        @Override
        public List<Loan> openLoans(String member) {
            return saved.stream().filter(l -> l.member().equals(member) && !l.returned()).toList();
        }

        @Override
        public String nextId() {
            return "L" + (saved.size() + 1);
        }

        @Override
        public void save(Loan loan) {
            saved.add(loan);
        }
    }

    final MemoryLoans loans = new MemoryLoans();
    final List<String> sent = new ArrayList<>();
    final Clock clock = Clock.fixed(Instant.parse("2026-03-10T09:00:00Z"), ZoneOffset.UTC);
    final LendBook service = new LendBook(catalog, loans, clock, (member, message) -> sent.add(member + ": " + message));

    @Test
    void lendingABook() {
        Loan loan = service.lend("9780306406157", "ana");
        assertEquals(new Loan("L1", "9780306406157", "ana", LocalDate.of(2026, 3, 31), false), loan);
        assertEquals(List.of(loan), loans.saved);
        assertEquals(List.of("ana: \"Data Structures\" is due back on 2026-03-31"), sent);
    }

    @Test
    void theRulesOfLending() {
        assertThrows(IllegalArgumentException.class, () -> service.lend("9780140449136", "ana"));
        loans.save(new Loan("L1", "x", "bob", LocalDate.of(2026, 3, 9), false));
        assertThrows(IllegalStateException.class, () -> service.lend("9780306406157", "bob"));
        for (int i = 0; i < 3; i++) {
            service.lend("9780306406157", "carla");
        }
        IllegalStateException e = assertThrows(IllegalStateException.class, () -> service.lend("9780306406157", "carla"));
        assertEquals("carla already has 3 books", e.getMessage());
        assertEquals(3, sent.stream().filter(s -> s.startsWith("carla")).count());
    }
}
