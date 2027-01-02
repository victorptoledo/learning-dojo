package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.Node.Binary;
import dojo.Node.Call;
import dojo.Node.Neg;
import dojo.Node.Num;
import dojo.Node.Var;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.stream.Collectors;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class ExprGradingTest {
    private static double value(String source, Map<String, Double> env) {
        return Expr.evaluate(Expr.parse(source), env);
    }

    private static double value(String source) {
        return value(source, Map.of());
    }

    // ---- the lexer ------------------------------------------------------------------------

    /** Tokens as "KIND text@pos", in one line. */
    private static String tokens(String source) {
        return Expr.tokenize(source).stream().map(t -> t.kind() + " " + t.text() + "@" + t.pos()).collect(Collectors.joining("  "));
    }

    @Test
    void tokens_have_kinds_texts_and_positions() {
        assertEquals(
                "IDENT max@2  OP (@5  IDENT a_1@6  OP ,@9  NUMBER 3.25@11  OP )@15  OP ^@16  NUMBER 2@17  EOF @19",
                tokens("  max(a_1, 3.25)^2 "));
        assertEquals("NUMBER 10@0  NUMBER 2.5@3  NUMBER 7@8  EOF @9", tokens("10 2.5\t\n7"));
    }

    @Test
    void empty_input_is_just_eof() {
        assertEquals("EOF @0", tokens(""));
        assertEquals("EOF @3", tokens("   "));
    }

    @ParameterizedTest
    @CsvSource(delimiter = ';', value = {"3.; 1", "1.2.3; 3", ".5; 0", "1 & 2; 2", "a = 1; 2", "x#; 1", "é; 0", "aé; 1", "٣; 0"})
    void unknown_characters_are_rejected_with_their_position(String source, int pos) {
        ParseError error = assertThrows(ParseError.class, () -> Expr.tokenize(source));
        assertEquals(pos, error.pos());
    }

    // ---- the parser -----------------------------------------------------------------------

    @ParameterizedTest
    @CsvSource(delimiter = ';', value = {
        "42; 42", "2.5; 2.5", "2.0; 2", "x; x", "1 + 2 * 3; (+ 1 (* 2 3))", "(1 + 2) * 3; (* (+ 1 2) 3)",
        "a - b - c; (- (- a b) c)", "a / b * c % d; (% (* (/ a b) c) d)", "2 ^ 3 ^ 2; (^ 2 (^ 3 2))",
        "a - b - c * 2 ^ 3 ^ 2; (- (- a b) (* c (^ 2 (^ 3 2))))", "-x; (neg x)", "--x; (neg (neg x))",
        "-2 ^ 2; (neg (^ 2 2))", "2 ^ -1; (^ 2 (neg 1))", "2 * -3; (* 2 (neg 3))", "1 - -1; (- 1 (neg 1))",
        "f(); (call f)", "max(a, b + 1, 3); (call max a (+ b 1) 3)",
        "max(1, min(2, 3)) ^ 2; (^ (call max 1 (call min 2 3)) 2)", "((((x)))); x",
    })
    void trees(String source, String expected) {
        assertEquals(expected, Expr.toSexpr(Expr.parse(source)));
    }

    @Test
    void parse_builds_the_node_records() {
        assertEquals(
                new Binary("+", new Neg(new Call("f", List.of(new Var("x")))), new Num(2)),
                Expr.parse("-f(x) + 2.0"));
    }

    @Test
    void deep_nesting() {
        assertEquals(new Num(1), Expr.parse("(".repeat(100) + "1" + ")".repeat(100)));
        assertEquals(300, value("1" + " + 1".repeat(299)));
    }

    @ParameterizedTest
    @CsvSource(delimiter = ';', value = {
        "''; 0", "1 +; 3", "(1 + 2; 6", "1 + 2); 5", "1 2; 2", "* 3; 0", "f(1,); 4", "f(1 2); 4", "x y; 2", "(); 1", "2 ^; 3",
    })
    void syntax_errors_point_at_the_offending_token(String source, int pos) {
        ParseError error = assertThrows(ParseError.class, () -> Expr.parse(source));
        assertEquals(pos, error.pos());
        assertTrue(error.getMessage().endsWith("at position " + pos), error.getMessage());
    }

    // ---- the evaluator --------------------------------------------------------------------

    @Test
    void evaluate_arithmetic() {
        assertEquals(-505, value("a - b - c * 2 ^ 3 ^ 2", Map.of("a", 10.0, "b", 3.0, "c", 1.0)));
        assertEquals(3.5, value("7 / 2"));
        assertEquals(1, value("7 % 3"));
        assertEquals(-1, value("-7 % 3"));
        assertEquals(-4, value("-2 ^ 2"));
        assertEquals(0.5, value("2 ^ -1"));
        assertEquals(0.1 + 0.2, value("0.1 + 0.2"));
    }

    @Test
    void evaluate_functions() {
        assertEquals(9, value("max(1, x, 3)", Map.of("x", 9.0)));
        assertEquals(7, value("min(4, 2) + abs(-5)"));
        assertEquals(4, value("sqrt(16)"));
    }

    @ParameterizedTest
    @ValueSource(strings = {"y + 1", "nope(1)", "1 / 0", "5 % (2 - 2)", "0 ^ -1", "sqrt(-1)", "min()", "abs(1, 2)", "max"})
    void evaluation_errors(String source) {
        assertThrows(EvalError.class, () -> value(source, Map.of("x", 1.0)));
    }

    // ---- random trees ---------------------------------------------------------------------

    private static final Map<String, Double> ENV = Map.of("x", 3.0, "y", -7.0);

    /** A random tree, its text with as few parentheses as possible, and its value. */
    private record Sample(Node node, String text, int level, double value) {
        static final int SUM = 1, PRODUCT = 2, UNARY = 3, POWER = 4, ATOM = 5;

        String in(int least) {
            return level < least ? "(" + text + ")" : text;
        }

        static Sample random(Random random, int depth) {
            int kind = depth == 0 ? random.nextInt(2) : random.nextInt(10);
            if (kind == 0) {
                int n = random.nextInt(21);
                return new Sample(new Num(n), "" + n, ATOM, n);
            }
            if (kind == 1) {
                String name = random.nextBoolean() ? "x" : "y";
                return new Sample(new Var(name), name, ATOM, ENV.get(name));
            }
            Sample a = random(random, depth - 1);
            if (kind == 2) {
                return new Sample(new Neg(a.node), "-" + a.in(UNARY), UNARY, -a.value);
            }
            if (kind == 3) {
                int n = random.nextInt(4);
                return new Sample(new Binary("^", a.node, new Num(n)), a.in(ATOM) + "^" + n, POWER, Math.pow(a.value, n));
            }
            Sample b = random(random, depth - 1);
            if (kind == 4) {
                return new Sample(new Call("max", List.of(a.node, b.node)), "max(" + a.text + ", " + b.text + ")", ATOM, Math.max(a.value, b.value));
            }
            return switch (kind) {
                case 5, 6 -> new Sample(new Binary("+", a.node, b.node), a.in(SUM) + " + " + b.in(PRODUCT), SUM, a.value + b.value);
                case 7, 8 -> new Sample(new Binary("-", a.node, b.node), a.in(SUM) + " - " + b.in(PRODUCT), SUM, a.value - b.value);
                default -> new Sample(new Binary("*", a.node, b.node), a.in(PRODUCT) + "*" + b.in(UNARY), PRODUCT, a.value * b.value);
            };
        }
    }

    @Test
    void random_trees_survive_printing_and_parsing() {
        Random random = new Random(2026);
        for (int round = 0; round < 1500; round++) {
            Sample sample = Sample.random(random, 5);
            Node parsed = Expr.parse(sample.text());
            assertEquals(sample.node(), parsed, sample.text());
            assertEquals(sample.value(), Expr.evaluate(parsed, ENV), sample.text());
        }
    }
}
