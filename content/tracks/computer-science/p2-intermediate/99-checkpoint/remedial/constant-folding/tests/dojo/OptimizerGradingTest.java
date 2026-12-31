package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.Expr.Bin;
import dojo.Expr.Num;
import dojo.Expr.Var;
import java.util.Map;
import java.util.Random;
import org.junit.jupiter.api.Test;

class OptimizerGradingTest {
    static final Expr X = new Var("x");
    static final Expr Y = new Var("y");

    static Expr n(long value) {
        return new Num(value);
    }

    static Expr bin(Expr left, char op, Expr right) {
        return new Bin(op, left, right);
    }

    static void becomes(String expected, Expr expr) {
        assertEquals(expected, Optimizer.simplify(expr).toString(), "from " + expr);
    }

    @Test
    void numbers_disappear() {
        becomes("6", bin(n(2), '*', n(3)));
        becomes("-2", bin(n(-7), '/', n(3)));
        becomes("9", bin(bin(n(1), '+', n(2)), '*', bin(n(5), '-', n(2))));
        becomes("x", X);
        becomes("4", n(4));
    }

    @Test
    void work_that_does_nothing() {
        for (Expr expr : new Expr[] {bin(X, '+', n(0)), bin(n(0), '+', X), bin(X, '-', n(0)), bin(X, '*', n(1)), bin(n(1), '*', X), bin(X, '/', n(1))}) {
            becomes("x", expr);
        }
        becomes("(0 - x)", bin(n(0), '-', X));
        becomes("(1 / x)", bin(n(1), '/', X));
        becomes("0", bin(X, '-', X));
        becomes("(x - y)", bin(X, '-', Y));
        becomes("0", bin(X, '*', n(0)));
        becomes("0", bin(n(0), '*', bin(X, '+', Y)));
    }

    @Test
    void one_result_makes_the_next_possible() {
        becomes("x", bin(X, '*', bin(n(3), '-', n(2))));
        becomes("y", bin(bin(X, '-', bin(X, '+', n(0))), '+', Y));
        becomes("(x + 5)", bin(bin(X, '+', n(2)), '+', n(3)));
        becomes("(x * 6)", bin(bin(X, '*', n(2)), '*', n(3)));
        becomes("x", bin(bin(X, '+', n(2)), '+', n(-2)));
        becomes("((x + 2) * 3)", bin(bin(X, '+', n(2)), '*', n(3)));
        becomes("((x - 2) - 3)", bin(bin(X, '-', n(2)), '-', n(3)));
    }

    @Test
    void a_program_that_fails_still_fails() {
        becomes("(1 / 0)", bin(n(1), '/', n(0)));
        becomes("((1 / 0) * 0)", bin(bin(n(1), '/', n(0)), '*', n(0)));
        becomes("(0 * (1 / x))", bin(n(0), '*', bin(n(1), '/', X)));
        becomes("(0 * (y + (1 / x)))", bin(n(0), '*', bin(Y, '+', bin(n(1), '/', X))));
        becomes("0", bin(n(0), '*', bin(X, '/', n(2))));
    }

    static Expr random(Random random, int depth) {
        int kind = random.nextInt(depth == 0 ? 2 : 6);
        if (kind == 0) {
            return n(random.nextInt(4) - 1);
        }
        return kind == 1 ? random.nextBoolean() ? X : Y : bin(random(random, depth - 1), "+-*/".charAt(random.nextInt(4)), random(random, depth - 1));
    }

    static String outcome(Expr expr, long x, long y) {
        try {
            return "" + Expr.run(expr, Map.of("x", x, "y", y));
        } catch (ArithmeticException e) {
            return "fails";
        }
    }

    @Test
    void random_programs_do_the_same_as_before() {
        assertThrows(ArithmeticException.class, () -> Expr.run(bin(n(1), '/', n(0)), Map.of()));
        Random random = new Random(11);
        for (int i = 0; i < 20_000; i++) {
            Expr expr = random(random, 4);
            Expr simple = Optimizer.simplify(expr);
            assertEquals(simple, Optimizer.simplify(simple), "a second pass changed " + expr);
            for (long x = -1; x <= 2; x++) {
                assertEquals(outcome(expr, x, 3), outcome(simple, x, 3), expr + " became " + simple);
            }
        }
    }
}
