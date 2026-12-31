package dojo;

public class QueryError extends RuntimeException {
    public QueryError(int line, String text) {
        super("line " + line + ": " + text);
    }
}
