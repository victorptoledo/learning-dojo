package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Test;

class QueryReaderGradingTest {
    static String show(List<Field> fields) {
        return String.join(" ", fields.stream().map(f -> (f.alias().equals(f.name()) ? "" : f.alias() + "=") + f.name()
                + (f.arguments().isEmpty() ? "" : f.arguments()) + (f.fields().isEmpty() ? "" : "[" + show(f.fields()) + "]")).toList());
    }

    static void reads(String expected, String text) {
        assertEquals(expected, show(QueryReader.read(text)));
    }

    static void mistake(int line, String text) {
        var e = assertThrows(QueryError.class, () -> QueryReader.read(text), text);
        assertTrue(e.getMessage().startsWith("line " + line + ": "), e.getMessage() + " for " + text);
    }

    @Test
    void fields_in_fields() {
        reads("a b", "{ a b }");
        reads("a[b[c d] e] f", "{a{b{c d}e}f}");
        reads("x=a y=a[z=b]", "{ x: a y:a{z :b} }");
        reads("_a9 trueish", "{ _a9 trueish }");
    }

    @Test
    void arguments_and_values() {
        reads("a{b=1, c=-20, d=true, e=false, f=null}", "{ a(b: 1, c: -20 d: true,,e:false f:null) }");
        var arguments = QueryReader.read("{ a(w: 5 x: \"5\" y: true z: null) }").getFirst().arguments();
        assertEquals(Arrays.asList(5L, "5", true, null), new ArrayList<>(arguments.values()));
    }

    @Test
    void texts_in_quotes() {
        var arguments = QueryReader.read("{ a(x: \"say \\\"hi\\\"\\n\\\\ { # } , ü\", y: \"\") }").getFirst().arguments();
        assertEquals("say \"hi\"\n\\ { # } , ü", arguments.get("x"));
        assertEquals("", arguments.get("y"));
    }

    @Test
    void spaces_commas_and_comments() {
        reads("a b{c=1}", "\n\n  {,, a,\t# the first } {\n b # the second\n ( # one\n c\r\n:1 ) }  # done");
    }

    @Test
    void mistakes_with_their_line() {
        mistake(1, "");
        mistake(1, "a");
        mistake(1, "{ }");
        mistake(1, "{ a() }");
        mistake(2, "{ a\n { } }");
        mistake(3, "{ a\n b\n");
        mistake(1, "{ a } b");
        mistake(2, "{ a(b: 1\n b: 2) }");
        mistake(2, "{ a(b: 1\n c 2) }");
        mistake(1, "{ a(b: c) }");
        mistake(1, "{ a(b: {) }");
        mistake(1, "{ 5 }");
        mistake(1, "{ a: }");
        mistake(2, "{ a(\nb: \"x\ny\") }");
        mistake(1, "{ a(b: \"\\q\") }");
        mistake(3, "{ a\n\n ? }");
    }
}
