package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.Decision.Status;
import java.time.LocalDate;
import java.util.List;
import java.util.TreeSet;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class DecisionLogGradingTest {
    static final String GOOD = "# 3. Use Java\n\nDate: 2031-05-02\nStatus: Proposed\n\n## Context\na\n\n## Decision\nb\n## Consequences\nc\n";

    /** "9A4,6" is the accepted decision 9 that replaces 4 and 6. A day in May can follow: "9A4,6@12". */
    static List<Decision> log(String... entries) {
        return Stream.of(entries).map(entry -> {
            String[] parts = entry.split("@");
            String[] numbers = parts[0].split("[A-Z]", 2);
            Status status = Stream.of(Status.values()).filter(s -> parts[0].contains(s == Status.REPLACED ? "X" : s.name().substring(0, 1))).findFirst().orElseThrow();
            var replaces = new TreeSet<Integer>();
            Stream.of(numbers[1].split(",")).filter(n -> !n.isEmpty()).map(Integer::valueOf).forEach(replaces::add);
            return new Decision(Integer.parseInt(numbers[0]), "t", status, LocalDate.of(2031, 5, parts.length > 1 ? Integer.parseInt(parts[1]) : 1), replaces);
        }).toList();
    }

    static void problems(List<Decision> log, String... problems) {
        assertEquals(List.of(problems), DecisionLog.problems(log));
    }

    @Test
    void lines_in_any_order() {
        var decision = new Decision(3, "Use Java", Status.PROPOSED, LocalDate.parse("2031-05-02"), new TreeSet<>());
        assertEquals(decision, DecisionLog.parse(GOOD));
        assertEquals(decision, DecisionLog.parse(GOOD.replace("\n", "\r\n")));
        assertEquals(Status.REPLACED, DecisionLog.parse(GOOD.replace("Proposed", "Replaced")).status());
        assertEquals(Status.REJECTED, DecisionLog.parse(GOOD.replace("Proposed", "Rejected")).status());
    }

    @Test
    void files_that_are_no_records() {
        for (String text : List.of("", GOOD.replace("# 3. ", "# "), GOOD.replace("Proposed", "Maybe"), GOOD.replace("Status", "State"), GOOD.replace("05-02", "02-30"),
                GOOD.replace("Date", "Day"), GOOD.replace("## Decision\nb\n", ""), GOOD.replace("\nb\n", "\n \n"), GOOD.replace("\nc\n", "\n"),
                GOOD.replace("Context", "x").replace("Decision", "Context").replace("x", "Decision"), GOOD.replace("Date", "Replaces: four\nDate"))) {
            assertThrows(IllegalArgumentException.class, () -> DecisionLog.parse(text), text);
        }
    }

    @Test
    void a_log_without_problems() {
        problems(log("3A1", "2A", "1X", "4P2", "5R2"));
        problems(List.of());
    }

    @Test
    void numbers_and_dates() {
        problems(log("2A@1", "4A@9", "5A@8", "7P", "7P", "8P@9"), "2 comes after a gap: 1 is missing", "4 comes after a gap: 3 is missing", "5 is older than 4", "7 is there twice");
    }

    @Test
    void replacing() {
        problems(log("1A3,40", "2X", "3A3", "4A1", "5A1", "6P2"),
                "1 replaces 3, which is newer", "1 replaces 40, which does not exist", "1 must have the status Replaced: see 4",
                "2 has the status Replaced, but by what?", "3 replaces 3, which is newer", "3 must have the status Replaced: see 1");
    }

    @Test
    void what_is_true_today() {
        var log = log("5A", "4P3", "3A1", "2R", "1A");
        assertEquals(List.of(3, 5), DecisionLog.inForce(log).stream().map(Decision::number).toList());
    }
}
