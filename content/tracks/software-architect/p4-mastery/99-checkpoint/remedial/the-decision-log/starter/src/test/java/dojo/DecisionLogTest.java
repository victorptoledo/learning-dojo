package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Decision.Status;
import java.time.LocalDate;
import java.util.List;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

class DecisionLogTest {
    static final String TEXT = """
            # 9. Use one database for each module

            Status: Accepted
            Date: 2031-05-02
            Replaces: 6, 4

            ## Context
            Everybody reads everything.
            ## Decision
            One database for each module.
            ## Consequences
            No joins between modules.
            """;

    @Test
    void a_good_record() {
        assertEquals(new Decision(9, "Use one database for each module", Status.ACCEPTED, LocalDate.parse("2031-05-02"), new TreeSet<>(List.of(4, 6))),
                DecisionLog.parse(TEXT));
    }
}
