package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class SheetGradingTest {
    /** A format the grader invents: every report must write through it unchanged. */
    static final class Tsv implements Format {
        @Override
        public String table(List<String> header, List<List<String>> rows) {
            var out = new StringBuilder(String.join("\t", header)).append('\n');
            for (List<String> row : rows) out.append(String.join("\t", row)).append('\n');
            return out.toString();
        }
    }

    private static List<String> walk(Range range) {
        var names = new ArrayList<String>();
        range.forEach(names::add);
        return names;
    }

    private static Sheet sample() {
        var sheet = new Sheet();
        sheet.set("A1", "2");
        sheet.set("B1", "=A1*3");
        sheet.set("A2", "2.5");
        return sheet;
    }

    private static List<Field> instanceFields(Class<?> type) {
        var fields = new ArrayList<Field>();
        for (Class<?> c = type; c != null && c != Object.class; c = c.getSuperclass()) {
            for (Field f : c.getDeclaredFields()) {
                if (!Modifier.isStatic(f.getModifiers()) && !f.isSynthetic()) fields.add(f);
            }
        }
        return fields;
    }

    @Test
    void formulas_follow_precedence_and_parentheses() {
        assertEquals(7, Formula.parse("1+2*3").eval(name -> 0));
        assertEquals(9, Formula.parse("(1+2)*3").eval(name -> 0));
        assertEquals(3, Formula.parse("10-4-3").eval(name -> 0));
        assertEquals(1, Formula.parse("8/4/2").eval(name -> 0));
        assertEquals(14, Formula.parse(" 2 * ( 3 + 4 ) ").eval(name -> 0));
        assertEquals(5, Formula.parse("2.5*2").eval(name -> 0));
    }

    @Test
    void formulas_read_cells_and_sums() {
        Map<String, Double> values = Map.of("A1", 1.0, "B1", 2.0, "C1", 3.0, "B2", 4.0, "C2", 5.0);
        Expr expr = Formula.parse("A1+SUM(B1:C2)*2");
        assertEquals(29, expr.eval(name -> values.getOrDefault(name, 0.0)));
        assertEquals(Set.of("A1", "B1", "C1", "B2", "C2"), new HashSet<>(expr.refs()));
        assertEquals(Set.of(), new HashSet<>(Formula.parse("1+2").refs()));
    }

    @Test
    void bad_formulas_are_rejected() {
        for (String bad : List.of("", "1+", "(1", "1)", "A0", "a1", "AA1", "A100", "SUM(A1)", "SUM(B2:A1)", "1 2", "1.", "2*/3")) {
            assertThrows(IllegalArgumentException.class, () -> Formula.parse(bad), bad);
        }
    }

    @Test
    void structure_each_kind_of_expression_is_its_own_class() {
        assertTrue(Expr.class.isInterface(), "Expr should be an interface");
        Set<Class<?>> kinds = new HashSet<>();
        for (String text : List.of("1", "A1", "1+2", "SUM(A1:A2)")) {
            kinds.add(Formula.parse(text).getClass());
        }
        assertEquals(4, kinds.size(), "a number, a reference, an operation and a SUM should be four classes implementing Expr");
    }

    @Test
    void ranges_walk_row_by_row() {
        assertEquals(List.of("A1", "B1", "C1", "A2", "B2", "C2"), walk(Range.parse("A1:C2")));
        assertEquals(List.of("B3"), walk(Range.parse("B3:B3")));
        assertEquals(26 * 99, walk(Range.parse("A1:Z99")).size());
        var range = Range.parse("A1:B1");
        var first = range.iterator();
        var second = range.iterator();
        assertEquals("A1", first.next());
        assertEquals("B1", first.next());
        assertFalse(first.hasNext());
        assertEquals("A1", second.next(), "each iterator walks the range on its own");
    }

    @Test
    void bad_ranges_are_rejected() {
        for (String bad : List.of("C2:A1", "A2:A1", "A1", "A1:", "a1:b2", "A0:B1", "A1:B100")) {
            assertThrows(IllegalArgumentException.class, () -> Range.parse(bad), bad);
        }
    }

    @Test
    void structure_a_range_computes_its_cells_as_it_goes() {
        assertTrue(Iterable.class.isAssignableFrom(Range.class), "Range should implement Iterable<String>");
        for (Field f : instanceFields(Range.class)) {
            Class<?> t = f.getType();
            assertFalse(Collection.class.isAssignableFrom(t) || Map.class.isAssignableFrom(t) || t.isArray(),
                    "Range should not store the list of its cells: " + f.getName());
        }
    }

    @Test
    void formulas_follow_their_inputs() {
        var sheet = new Sheet();
        sheet.set("A1", "2");
        sheet.set("B1", "=A1*3");
        assertEquals(6, sheet.value("B1"));
        sheet.set("A1", "5");
        assertEquals(15, sheet.value("B1"));
        sheet.set("C1", "=B1+A1");
        assertEquals(20, sheet.value("C1"));
        sheet.set("A2", "-3.5");
        assertEquals(-3.5, sheet.value("A2"));
        assertEquals("=A1*3", sheet.input("B1"));
        assertEquals(0, sheet.value("Z9"));
        assertEquals("", sheet.input("Z9"));
    }

    @Test
    void set_returns_the_changed_cells_in_dependency_order() {
        var sheet = new Sheet();
        sheet.set("A1", "1");
        sheet.set("B1", "=A1+1");
        sheet.set("C1", "=A1*2");
        sheet.set("D1", "=B1+C1");
        sheet.set("E1", "=A1*0");
        List<String> changed = sheet.set("A1", "2");
        assertEquals(Set.of("A1", "B1", "C1", "D1"), new HashSet<>(changed), "E1 stays 0, so it did not change");
        assertEquals(4, changed.size());
        assertEquals("A1", changed.getFirst());
        assertEquals("D1", changed.getLast());
        assertEquals(7, sheet.value("D1"));
        assertEquals(List.of(), sheet.set("A1", "2"));
        assertEquals(List.of("F1"), sheet.set("F1", "=1+1"));
    }

    @Test
    void clearing_a_cell_updates_its_dependents() {
        var sheet = new Sheet();
        sheet.set("A1", "4");
        sheet.set("B1", "=A1+1");
        assertEquals(List.of("A1", "B1"), sheet.set("A1", ""));
        assertEquals(1, sheet.value("B1"));
        assertEquals("", sheet.input("A1"));
    }

    @Test
    void cycles_are_refused_and_change_nothing() {
        var sheet = new Sheet();
        sheet.set("A1", "1");
        sheet.set("B1", "=A1+1");
        assertThrows(IllegalArgumentException.class, () -> sheet.set("A1", "=B1"));
        assertEquals("1", sheet.input("A1"));
        assertEquals(2, sheet.value("B1"));
        assertThrows(IllegalArgumentException.class, () -> sheet.set("C1", "=C1"));
        assertEquals("", sheet.input("C1"));
        assertThrows(IllegalArgumentException.class, () -> sheet.set("D1", "=SUM(A1:E1)"));
        assertEquals(List.of("D1"), sheet.set("D1", "=SUM(A1:C1)"));
        assertEquals(3, sheet.value("D1"));
    }

    @Test
    void bad_inputs_are_rejected() {
        var sheet = new Sheet();
        sheet.set("A1", "1");
        assertThrows(IllegalArgumentException.class, () -> sheet.set("A1", "abc"));
        assertThrows(IllegalArgumentException.class, () -> sheet.set("A1", "=1+"));
        assertThrows(IllegalArgumentException.class, () -> sheet.set("a1", "1"));
        assertThrows(IllegalArgumentException.class, () -> sheet.set("A1", "1e3"));
        assertEquals("1", sheet.input("A1"));
    }

    @Test
    void structure_cells_do_not_know_each_other() throws Exception {
        Class<?> cell = Class.forName("dojo.Cell");
        for (Field f : instanceFields(cell)) {
            Class<?> t = f.getType();
            assertFalse(t == cell || t == Sheet.class || Collection.class.isAssignableFrom(t) || Map.class.isAssignableFrom(t) || t.isArray(),
                    "a Cell talks to other cells only through the Sheet, so it should not hold them: " + f.getName());
        }
    }

    @Test
    void snapshots_restore_values_inputs_and_styles() {
        var sheet = sample();
        sheet.style("A1", true, "red");
        Style red = sheet.styleOf("A1");
        Snapshot snapshot = sheet.save();
        sheet.set("A1", "10");
        sheet.set("C1", "=B1");
        sheet.style("A1", false, "blue");
        assertEquals(30, sheet.value("C1"));
        sheet.restore(snapshot);
        assertEquals(6, sheet.value("B1"));
        assertEquals("2", sheet.input("A1"));
        assertEquals("", sheet.input("C1"));
        assertEquals(0, sheet.value("C1"));
        assertSame(red, sheet.styleOf("A1"));
        sheet.set("A1", "4");
        assertEquals(12, sheet.value("B1"), "after a restore the formulas still follow their inputs");
        sheet.restore(snapshot);
        assertEquals(6, sheet.value("B1"), "a snapshot does not change after it is taken");
    }

    @Test
    void structure_a_snapshot_is_opaque() {
        assertNotSame(Sheet.class, Snapshot.class);
        for (var m : Snapshot.class.getDeclaredMethods()) {
            assertFalse(Modifier.isPublic(m.getModifiers()), "only the Sheet may read a Snapshot: " + m.getName());
        }
        for (var f : Snapshot.class.getDeclaredFields()) {
            assertFalse(Modifier.isPublic(f.getModifiers()), "only the Sheet may read a Snapshot: " + f.getName());
        }
    }

    @Test
    void styles_are_shared_between_cells_that_look_the_same() {
        var sheet = new Sheet();
        assertEquals(1, sheet.distinctStyles());
        assertSame(sheet.styleOf("A1"), sheet.styleOf("B2"));
        assertEquals(new Style(false, "black"), sheet.styleOf("A1"));
        for (Range range : List.of(Range.parse("A1:Z99"))) {
            for (String name : range) {
                sheet.style(name, Integer.parseInt(name.substring(1)) % 2 == 0, "red");
            }
        }
        assertEquals(3, sheet.distinctStyles());
        assertSame(sheet.styleOf("A2"), sheet.styleOf("Z98"));
        assertSame(sheet.styleOf("A1"), sheet.styleOf("Q37"));
        assertNotEquals(sheet.styleOf("A1"), sheet.styleOf("A2"));
        assertEquals("red", sheet.styleOf("A1").color());
        assertFalse(sheet.styleOf("A1").bold());
    }

    @Test
    void structure_a_style_cannot_change() {
        for (Field f : instanceFields(Style.class)) {
            assertTrue(Modifier.isFinal(f.getModifiers()), "Style is shared, so its fields must be final: " + f.getName());
        }
    }

    @Test
    void reports_in_csv_and_markdown() {
        var sheet = sample();
        var range = Range.parse("A1:B2");
        assertEquals("#,A,B\n1,2,6\n2,2.5,0\n", new ValuesReport(new CsvFormat()).render(sheet, range));
        assertEquals("| # | A | B |\n| --- | --- | --- |\n| 1 | 2 | 6 |\n| 2 | 2.5 | 0 |\n",
                new ValuesReport(new MarkdownFormat()).render(sheet, range));
        assertEquals("#,A,B\n1,2,=A1*3\n2,2.5,\n", new FormulasReport(new CsvFormat()).render(sheet, range));
        assertEquals("#,B,C\n1,6,0\n", new ValuesReport(new CsvFormat()).render(sheet, Range.parse("B1:C1")));
    }

    @Test
    void formats_escape_what_needs_it() {
        assertEquals("a,\"b,c\"\n\"x\"\"y\",z\n\"1\n2\",\n",
                new CsvFormat().table(List.of("a", "b,c"), List.of(List.of("x\"y", "z"), List.of("1\n2", ""))));
        assertEquals("| a\\|b |\n| --- |\n| c |\n", new MarkdownFormat().table(List.of("a|b"), List.of(List.of("c"))));
    }

    @Test
    void a_new_format_works_with_every_report() {
        var sheet = sample();
        var range = Range.parse("A1:B1");
        assertEquals("#\tA\tB\n1\t2\t6\n", new ValuesReport(new Tsv()).render(sheet, range));
        assertEquals("#\tA\tB\n1\t2\t=A1*3\n", new FormulasReport(new Tsv()).render(sheet, range));
    }

    @Test
    void structure_reports_hold_a_format() {
        Class<?> values = ValuesReport.class.getSuperclass();
        assertNotSame(Object.class, values, "ValuesReport and FormulasReport should share a Report superclass");
        assertSame(values, FormulasReport.class.getSuperclass(), "ValuesReport and FormulasReport should share a Report superclass");
        assertTrue(Arrays.stream(values.getDeclaredFields()).anyMatch(f -> f.getType() == Format.class),
                "the shared Report should hold the Format it writes through");
        for (Class<?> report : List.of(ValuesReport.class, FormulasReport.class)) {
            assertTrue(Arrays.stream(report.getDeclaredFields()).noneMatch(f -> f.getType() == Format.class || Format.class.isAssignableFrom(f.getType())),
                    "the Format belongs to the shared Report, not to " + report.getSimpleName());
        }
    }
}
