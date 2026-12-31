package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Expr.Bin;
import dojo.Expr.Num;
import dojo.Expr.Var;
import org.junit.jupiter.api.Test;

class OptimizerTest {
    @Test
    void the_seconds_of_some_days() {
        Expr seconds = new Bin('*', new Num(60), new Bin('*', new Num(60), new Num(24)));
        Expr all = new Bin('+', new Bin('*', new Var("day"), seconds), new Num(0));
        assertEquals("(day * 86400)", Optimizer.simplify(all).toString());
    }
}
