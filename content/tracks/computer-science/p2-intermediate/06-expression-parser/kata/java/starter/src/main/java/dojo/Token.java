package dojo;

/** A piece of the source: what it is, its text, and the position of its first character. */
public record Token(Kind kind, String text, int pos) {
    public enum Kind { NUMBER, IDENT, OP, EOF }
}
