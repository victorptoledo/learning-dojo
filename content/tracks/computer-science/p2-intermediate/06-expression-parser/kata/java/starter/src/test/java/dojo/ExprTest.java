package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Token.Kind;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ExprTest {
    @Test
    void tokens_of_a_small_expression() {
        assertEquals(
                List.of(new Token(Kind.IDENT, "x", 0), new Token(Kind.OP, "*", 1), new Token(Kind.NUMBER, "2", 2), new Token(Kind.EOF, "", 3)),
                Expr.tokenize("x*2"));
    }

    @Test
    void precedence_shows_in_the_tree() {
        assertEquals("(+ 1 (* 2 x))", Expr.toSexpr(Expr.parse("1 + 2 * x")));
    }

    @Test
    void evaluate_with_a_variable() {
        assertEquals(21, Expr.evaluate(Expr.parse("1 + 2 * x"), Map.of("x", 10.0)));
    }
}
