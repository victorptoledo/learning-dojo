package dojo.guard;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage4AdrTest {

    static final String SEVEN = """
            # 7. Use PostgreSQL for orders
            Date: 2026-03-01
            Status: Accepted
            Supersedes: 3, 4

            ## Context
            Status: this line is in the body and is not read.
            """;

    static Adr adr(int n, String title, String date, String status, Integer... supersedes) {
        return new Adr(n, title, LocalDate.parse(date), status, List.of(supersedes));
    }

    @Test
    void parsingTheHeader() {
        assertEquals(adr(7, "Use PostgreSQL for orders", "2026-03-01", "Accepted", 3, 4), Adr.parse(SEVEN));
        assertEquals(adr(1, "Record decisions", "2025-01-10", "Accepted"), Adr.parse("# 1. Record decisions\r\nStatus: Accepted\r\nDate: 2025-01-10\r\n"));
    }

    @Test
    void parsingRefusesBrokenHeaders() {
        assertThrows(IllegalArgumentException.class, () -> Adr.parse("# Use Kafka\nDate: 2026-01-01\nStatus: Accepted"));
        assertThrows(IllegalArgumentException.class, () -> Adr.parse("# 2. Use Kafka\nStatus: Accepted"));
        assertThrows(IllegalArgumentException.class, () -> Adr.parse("# 2. Use Kafka\nDate: 2026-02-30\nStatus: Accepted"));
        assertThrows(IllegalArgumentException.class, () -> Adr.parse("# 2. Use Kafka\nDate: 2026-01-01\nStatus: Maybe"));
        assertThrows(IllegalArgumentException.class, () -> Adr.parse("# 2. Use Kafka\nDate: 2026-01-01\nStatus: Accepted\nOwner: ana"));
    }

    static final List<Adr> LOG = List.of(
            adr(1, "Record decisions", "2025-01-10", "Accepted"),
            adr(3, "Use MySQL", "2025-02-01", "Superseded"),
            adr(4, "Use a shared database", "2025-02-02", "Accepted"),
            adr(7, "Use PostgreSQL for orders", "2026-03-01", "Accepted", 3, 4),
            adr(8, "Adopt GraphQL", "2026-01-01", "Proposed"),
            adr(9, "Split billing", "2026-03-20", "Proposed"),
            adr(10, "Drop the monolith", "2026-02-01", "Accepted", 11, 12),
            adr(11, "Keep the monolith", "2026-03-05", "Superseded"),
            adr(5, "Use SOAP", "2025-05-05", "Superseded"));

    @Test
    void theLifecycleIsChecked() {
        assertEquals(List.of(
                "ADR 5 says Superseded but nothing supersedes it",
                "ADR 4 is superseded by ADR 7 but says Accepted",
                "ADR 8 has been proposed for 79 days",
                "ADR 10 supersedes ADR 11, which is newer",
                "ADR 10 supersedes unknown ADR 12"), AdrLog.check(LOG, LocalDate.of(2026, 3, 21), 30));
    }

    @Test
    void aHealthyLogHasNoProblems() {
        List<Adr> ok = List.of(adr(1, "A", "2026-01-01", "Superseded"), adr(2, "B", "2026-02-01", "Accepted", 1),
                adr(3, "C", "2026-03-01", "Proposed"));
        assertEquals(List.of(), AdrLog.check(ok, LocalDate.of(2026, 3, 31), 30));
        assertEquals(List.of("ADR 2 is used twice"), AdrLog.check(List.of(adr(2, "B", "2026-02-01", "Accepted"),
                adr(2, "B again", "2026-02-02", "Accepted")), LocalDate.of(2026, 3, 1), 30));
    }

    @Test
    void theIndex() {
        assertEquals(List.of(
                "| # | Decision | Status |",
                "| --- | --- | --- |",
                "| 1 | Record decisions | Accepted |",
                "| 3 | Use MySQL | Superseded by 7 |",
                "| 4 | Use a shared database | Superseded by 7 |",
                "| 5 | Use SOAP | Superseded |",
                "| 7 | Use PostgreSQL for orders | Accepted |"), AdrLog.index(LOG).subList(0, 7));
    }
}
