package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class SheetTest {
    @Test
    void formulas_follow_precedence() {
        assertEquals(7, Formula.parse("1+2*3").eval(name -> 0));
        assertEquals(9, Formula.parse("(1+2)*3").eval(name -> 0));
    }

    @Test
    void ranges_walk_row_by_row() {
        var names = new ArrayList<String>();
        Range.parse("A1:B2").forEach(names::add);
        assertEquals(List.of("A1", "B1", "A2", "B2"), names);
    }

    @Test
    void formulas_follow_their_inputs() {
        var sheet = new Sheet();
        sheet.set("A1", "2");
        sheet.set("B1", "=A1*3");
        sheet.set("A1", "5");
        assertEquals(15, sheet.value("B1"));
    }
}
