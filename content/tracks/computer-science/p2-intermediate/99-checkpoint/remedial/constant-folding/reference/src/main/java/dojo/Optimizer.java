package dojo;

import dojo.Expr.Bin;
import dojo.Expr.Num;
import dojo.Expr.Var;

/** Makes a tree smaller without changing its meaning. */
public class Optimizer {
    private static final Expr ZERO = new Num(0);
    private static final Expr ONE = new Num(1);

    public static Expr simplify(Expr expr) {
        return expr instanceof Bin(char op, Expr left, Expr right) ? join(op, simplify(left), simplify(right)) : expr;
    }

    /** Puts two sides together that are already simple. */
    private static Expr join(char op, Expr left, Expr right) {
        if (left instanceof Num(long a) && right instanceof Num(long b) && !(op == '/' && b == 0)) {
            return new Num(Expr.apply(op, a, b));
        }
        if (left instanceof Bin(char inner, Expr x, Num(long a)) && right instanceof Num(long b)
                && inner == op && (op == '+' || op == '*')) {
            return join(op, x, new Num(Expr.apply(op, a, b)));
        }
        Expr whole = new Bin(op, left, right);
        return switch (op) {
            case '+' -> right.equals(ZERO) ? left : left.equals(ZERO) ? right : whole;
            case '-' -> right.equals(ZERO) ? left : left instanceof Var && left.equals(right) ? ZERO : whole;
            case '*' -> {
                if (left.equals(ONE)) {
                    yield right;
                }
                if (right.equals(ONE)) {
                    yield left;
                }
                boolean nothing = left.equals(ZERO) && !canFail(right) || right.equals(ZERO) && !canFail(left);
                yield nothing ? ZERO : whole;
            }
            default -> right.equals(ONE) ? left : whole;
        };
    }

    private static boolean canFail(Expr expr) {
        return expr instanceof Bin(char op, Expr left, Expr right)
                && (canFail(left) || canFail(right) || op == '/' && !(right instanceof Num(long value) && value != 0));
    }
}
