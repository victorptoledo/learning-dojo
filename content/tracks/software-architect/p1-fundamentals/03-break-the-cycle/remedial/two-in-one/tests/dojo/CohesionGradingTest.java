package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Arrays;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class CohesionGradingTest {
    /** "a:x,y>b" is the method a that uses the fields x and y and calls b. The constructor is "new". */
    static List<Method> type(String text) {
        return Stream.of(text.split(" ")).map(m -> {
            String[] calls = m.split(">", 2);
            String[] fields = calls[0].split(":", 2);
            return new Method(fields[0].equals("new") ? "<init>" : fields[0], set(fields.length > 1 ? fields[1] : ""), set(calls.length > 1 ? calls[1] : ""));
        }).toList();
    }

    static Set<String> set(String names) {
        return Arrays.stream(names.split(",")).filter(name -> !name.isEmpty()).collect(Collectors.toSet());
    }

    static void groups(String expected, String text) {
        assertEquals(expected, Cohesion.groups(type(text)).toString());
    }

    @Test
    void together_goes_on() {
        groups("[[a, b, c]]", "a:x b:y c:x,y");
        groups("[[a, b, c, d]]", "a:x b:y d>c c>a,b");
        groups("[[a, d], [b, c]]", "d:x c:y b>c a>d");
        groups("[[a], [b]]", "b a");
        groups("[[a]]", "a>a");
    }

    @Test
    void constructors_do_not_count() {
        groups("[[a], [b]]", "new:x,y>a,b a:x b:y");
        groups("[]", "new:x");
    }

    @Test
    void plain_getters_do_not_count() {
        groups("[[a]]", "a:x getY:y setY:y isZ:z");
        groups("[[a, getX]]", "a>getX getX:x");
        groups("[[a], [getAll]]", "a:x getAll:y,z");
        groups("[[a], [getTotal, sum]]", "a:x getTotal:y>sum sum");
        groups("[[a]]", "a:x getY:y new:x>getY");
        groups("[[a], [reset]]", "a:x reset:y");
    }

    @Test
    void calls_to_other_classes_connect_nothing() {
        groups("[[a], [b]]", "a:x>toString b:y>toString");
    }

    @Test
    void the_advice() {
        assertEquals("split into 3: [a, d] with x, y; [b] with no fields; [c] with z", Cohesion.advice(type("c:z d:y a:x,y b")).orElse("none"));
        assertEquals("none", Cohesion.advice(type("a:x b:x")).orElse("none"));
        assertEquals("none", Cohesion.advice(List.of()).orElse("none"));
    }
}
