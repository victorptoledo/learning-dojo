package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class HistoryGradingTest {
    /** "ab a bc" are three commits. */
    static History history(String commits, int largest) {
        return new History(Stream.of(commits.split(" ")).map(c -> Set.of(c.split(""))).toList(), largest);
    }

    static String pairs(History history, int atLeast, double from) {
        return String.join(" ", history.pairs(atLeast, from).stream().map(p -> p.first() + p.second() + p.coupling()).toList());
    }

    static String services(History history, int atLeast, double from) {
        return String.join(" ", history.services(atLeast, from).stream().map(service -> String.join("", service)).toList());
    }

    @Test
    void counting() {
        var history = history("ab ab a a a b", 9);
        assertEquals(2, history.together("b", "a"));
        assertEquals(2.0 / 3, history.coupling("a", "b"), 1e-9);
        assertEquals(0, history.coupling("a", "x"));
        assertEquals(0, history.coupling("x", "y"));
    }

    @Test
    void a_huge_commit_says_nothing() {
        var history = history("abcd abcd ab a cd c", 3);
        assertEquals(1, history.together("a", "b"));
        assertEquals(0.5, history.coupling("c", "d") / 2);
        assertEquals(0, history.together("a", "c"));
        assertEquals("ab cd", services(history("abcde ab ab cd cd", 4), 1, 0.5), "e is only in the huge commit");
    }

    @Test
    void the_strongest_pair_first() {
        var history = history("bz bz az az az a a b b ac ac c c", 9);
        assertEquals("az0.6 ac0.5 bz0.5", pairs(history, 2, 0.5));
        assertEquals("az0.6", pairs(history, 3, 0.1));
        assertEquals("az0.6", pairs(history, 1, 0.6));
        assertEquals("", pairs(history, 2, 0.7));
    }

    @Test
    void from_pair_to_pair() {
        var history = history("ab ab bc bc de de f g fg", 9);
        assertEquals("abc de f g", services(history, 2, 0.5));
        assertEquals("abc de fg", services(history, 1, 0.5));
        assertEquals("a b c d e f g", services(history, 3, 0));
        assertEquals("abcd e", services(history("ad ad bc bc cd cd e", 9), 2, 0.1));
    }

    @Test
    void no_history() {
        assertEquals(List.of(), new History(List.of(), 5).pairs(0, 0));
        assertEquals(List.of(), new History(List.of(), 5).services(0, 0));
    }
}
