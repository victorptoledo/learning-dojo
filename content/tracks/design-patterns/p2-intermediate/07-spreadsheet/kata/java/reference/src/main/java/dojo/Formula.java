package dojo;

import java.util.regex.Pattern;

/** A recursive-descent parser that turns formula text into an expression tree. */
public final class Formula {
    private static final Pattern REF = Pattern.compile("[A-Z][1-9][0-9]?");

    private final String text;
    private int pos;

    private Formula(String text) {
        this.text = text;
    }

    public static Expr parse(String text) {
        var parser = new Formula(text);
        Expr expr = parser.expr();
        parser.skipSpaces();
        if (parser.pos != text.length()) {
            throw parser.error();
        }
        return expr;
    }

    private Expr expr() {
        Expr left = term();
        while (peek() == '+' || peek() == '-') {
            char op = text.charAt(pos++);
            left = new Binary(op, left, term());
        }
        return left;
    }

    private Expr term() {
        Expr left = factor();
        while (peek() == '*' || peek() == '/') {
            char op = text.charAt(pos++);
            left = new Binary(op, left, factor());
        }
        return left;
    }

    private Expr factor() {
        char c = peek();
        if (c == '(') {
            pos++;
            Expr inner = expr();
            expect(')');
            return inner;
        }
        if (Character.isDigit(c)) {
            int start = pos;
            while (pos < text.length() && Character.isDigit(text.charAt(pos))) pos++;
            if (pos < text.length() && text.charAt(pos) == '.') {
                pos++;
                int digits = pos;
                while (pos < text.length() && Character.isDigit(text.charAt(pos))) pos++;
                if (pos == digits) throw error();
            }
            return new Num(Double.parseDouble(text.substring(start, pos)));
        }
        if (text.startsWith("SUM(", pos)) {
            pos += 4;
            String from = ref();
            expect(':');
            String to = ref();
            expect(')');
            return new Sum(Range.parse(from + ":" + to));
        }
        return new Ref(ref());
    }

    private String ref() {
        skipSpaces();
        int end = pos;
        while (end < text.length() && Character.isLetterOrDigit(text.charAt(end))) end++;
        String name = text.substring(pos, end);
        if (!REF.matcher(name).matches()) {
            throw error();
        }
        pos = end;
        return name;
    }

    private void expect(char c) {
        if (peek() != c) {
            throw error();
        }
        pos++;
    }

    private char peek() {
        skipSpaces();
        return pos < text.length() ? text.charAt(pos) : '\0';
    }

    private void skipSpaces() {
        while (pos < text.length() && text.charAt(pos) == ' ') pos++;
    }

    private IllegalArgumentException error() {
        return new IllegalArgumentException("cannot read the formula " + text + " at position " + pos);
    }
}
