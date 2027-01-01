package dojo;

import dojo.Node.Binary;
import dojo.Node.Call;
import dojo.Node.Neg;
import dojo.Node.Num;
import dojo.Node.Var;
import dojo.Token.Kind;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/** A lexer, a recursive-descent parser and a tree-walking evaluator for arithmetic expressions. */
public final class Expr {
    private Expr() {}

    /** The tokens of the source, ending with an EOF token. */
    public static List<Token> tokenize(String source) {
        List<Token> tokens = new ArrayList<>();
        Matcher matcher = TOKEN.matcher(source);
        int pos = 0;
        while (pos < source.length()) {
            if (!matcher.find(pos) || matcher.start() != pos) {
                throw new ParseError("unexpected character '" + source.charAt(pos) + "'", pos);
            }
            for (Kind kind : List.of(Kind.NUMBER, Kind.IDENT, Kind.OP)) {
                if (matcher.group(kind.name()) != null) {
                    tokens.add(new Token(kind, matcher.group(), pos));
                }
            }
            pos = matcher.end();
        }
        tokens.add(new Token(Kind.EOF, "", source.length()));
        return tokens;
    }

    /** The tree of a whole expression. */
    public static Node parse(String source) {
        Parser parser = new Parser(tokenize(source));
        Node node = parser.expr();
        if (parser.peek().kind() != Kind.EOF) {
            throw parser.unexpected("the end of the expression");
        }
        return node;
    }

    /** The tree as nested parentheses: (+ 1 (* 2 x)), (neg x), (call max a b). */
    public static String toSexpr(Node node) {
        return switch (node) {
            case Num(double value) -> value == Math.rint(value) ? "%.0f".formatted(value) : Double.toString(value);
            case Var(String name) -> name;
            case Neg(Node operand) -> "(neg " + toSexpr(operand) + ")";
            case Binary(String op, Node left, Node right) -> "(" + op + " " + toSexpr(left) + " " + toSexpr(right) + ")";
            case Call(String name, List<Node> args) ->
                    "(call " + name + args.stream().map(arg -> " " + toSexpr(arg)).collect(Collectors.joining()) + ")";
        };
    }

    /** The value of a tree, with variables from env and the functions of Builtins. */
    public static double evaluate(Node node, Map<String, Double> env) {
        return switch (node) {
            case Num(double value) -> value;
            case Var(String name) -> {
                if (!env.containsKey(name)) {
                    throw new EvalError("unknown variable " + name);
                }
                yield env.get(name);
            }
            case Neg(Node operand) -> -evaluate(operand, env);
            case Binary(String op, Node left, Node right) -> apply(op, evaluate(left, env), evaluate(right, env));
            case Call(String name, List<Node> args) ->
                    call(name, args.stream().mapToDouble(arg -> evaluate(arg, env)).toArray());
        };
    }

    private static final Pattern TOKEN = Pattern.compile(
            "\\s+|(?<NUMBER>[0-9]+(\\.[0-9]+)?)|(?<IDENT>[A-Za-z_][A-Za-z0-9_]*)|(?<OP>[-+*/%^(),])");

    private static double apply(String op, double a, double b) {
        if (b == 0 && (op.equals("/") || op.equals("%")) || op.equals("^") && a == 0 && b < 0) {
            throw new EvalError("division by zero");
        }
        return switch (op) {
            case "+" -> a + b;
            case "-" -> a - b;
            case "*" -> a * b;
            case "/" -> a / b;
            case "%" -> a % b;
            case "^" -> Math.pow(a, b);
            default -> throw new EvalError("unknown operator " + op);
        };
    }

    private static double call(String name, double[] args) {
        Builtins.Builtin builtin = Builtins.ALL.get(name);
        if (builtin == null) {
            throw new EvalError("unknown function " + name);
        }
        if (args.length < builtin.minArgs() || args.length > builtin.maxArgs()) {
            throw new EvalError("wrong number of arguments for " + name);
        }
        if (name.equals("sqrt") && args[0] < 0) {
            throw new EvalError("the square root of a negative number");
        }
        return builtin.function().applyAsDouble(args);
    }

    private static final class Parser {
        private final List<Token> tokens;
        private int next;

        Parser(List<Token> tokens) {
            this.tokens = tokens;
        }

        Token peek() {
            return tokens.get(next);
        }

        Token advance() {
            return tokens.get(next++);
        }

        boolean at(String... texts) {
            return peek().kind() == Kind.OP && List.of(texts).contains(peek().text());
        }

        void expect(String text) {
            if (!at(text)) {
                throw unexpected("'" + text + "'");
            }
            advance();
        }

        ParseError unexpected(String wanted) {
            String found = peek().kind() == Kind.EOF ? "the end" : "'" + peek().text() + "'";
            return new ParseError("expected " + wanted + " but found " + found, peek().pos());
        }

        Node expr() {
            Node node = term();
            while (at("+", "-")) {
                node = new Binary(advance().text(), node, term());
            }
            return node;
        }

        Node term() {
            Node node = unary();
            while (at("*", "/", "%")) {
                node = new Binary(advance().text(), node, unary());
            }
            return node;
        }

        Node unary() {
            if (!at("-")) {
                return power();
            }
            advance();
            return new Neg(unary());
        }

        Node power() {
            Node base = atom();
            return at("^") ? new Binary(advance().text(), base, unary()) : base;
        }

        Node atom() {
            if (at("(")) {
                advance();
                Node node = expr();
                expect(")");
                return node;
            }
            return switch (peek().kind()) {
                case NUMBER -> new Num(Double.parseDouble(advance().text()));
                case IDENT -> {
                    String name = advance().text();
                    yield at("(") ? new Call(name, arguments()) : new Var(name);
                }
                default -> throw unexpected("a number, a name or '('");
            };
        }

        List<Node> arguments() {
            List<Node> args = new ArrayList<>();
            expect("(");
            if (!at(")")) {
                args.add(expr());
                while (at(",")) {
                    advance();
                    args.add(expr());
                }
            }
            expect(")");
            return args;
        }
    }
}
