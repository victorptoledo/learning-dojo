package dojo.smells;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.smells.Duplicates.Clone;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage4DuplicationTest {

    static final List<String> INVOICE = List.of(
            "class Invoice {",
            "  long total() {",
            "    long sum = 0;",
            "    for (Line l : lines) {",
            "      sum += l.price() * l.qty();",
            "    }",
            "    return sum;",
            "  }",
            "}");

    static final List<String> QUOTE = List.of(
            "class Quote {",
            "  // same as Invoice, for now",
            "  long total() {",
            "",
            "    long   sum = 0;",
            "    for (Line l : lines) {",
            "        sum += l.price() * l.qty();",
            "    }",
            "    return sum;",
            "  }",
            "  long tax() { return 0; }",
            "}");

    @Test
    void copiesAreFoundDespiteWhitespaceAndComments() {
        assertEquals(List.of(new Clone("Invoice", 2, "Quote", 3, 7)), Duplicates.find(Map.of("Invoice", INVOICE, "Quote", QUOTE), 4));
    }

    @Test
    void shortRunsAreNotClones() {
        assertEquals(List.of(), Duplicates.find(Map.of("Invoice", INVOICE, "Quote", QUOTE), 8));
        assertThrows(IllegalArgumentException.class, () -> Duplicates.find(Map.of(), 0));
    }

    @Test
    void copiesInsideOneFileDoNotOverlap() {
        List<String> twice = List.of("a();", "b();", "c();", "x();", "a();", "b();", "c();");
        assertEquals(List.of(new Clone("Same", 1, "Same", 5, 3)), Duplicates.find(Map.of("Same", twice), 3));
        List<String> repeated = List.of("a();", "a();", "a();", "a();");
        assertEquals(List.of(new Clone("Rep", 1, "Rep", 3, 2)), Duplicates.find(Map.of("Rep", repeated), 2));
    }

    @Test
    void threeCopiesMakeThreePairs() {
        List<String> code = List.of("x = 1;", "y = 2;", "z = 3;");
        assertEquals(List.of(new Clone("A", 1, "B", 1, 3), new Clone("A", 1, "C", 1, 3), new Clone("B", 1, "C", 1, 3)),
                Duplicates.find(Map.of("C", code, "A", code, "B", code), 3));
    }

    @Test
    void clonesBecomeSmellsOnBothSides() {
        assertEquals(List.of(
                new Smell("duplicated-code", "Invoice", "7 lines, also in Quote:3"),
                new Smell("duplicated-code", "Quote", "7 lines, also in Invoice:2")),
                Duplicates.smells(List.of(new Clone("Invoice", 2, "Quote", 3, 7))));
    }
}
