package dojo;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Reads the text of a GraphQL query. */
public class QueryReader {
    private static final Pattern SPACE = Pattern.compile("(?:[\\s,\\uFEFF]|#[^\\n]*)*");
    private static final Pattern TOKEN = Pattern.compile("[_A-Za-z][_0-9A-Za-z]*|-?[0-9]+|\"(?:[^\"\\\\\\n]|\\\\[\"\\\\n])*\"|[{}():]");

    private final String text;
    private int position;
    private int line = 1;
    /** The next piece, or an empty text at the end. */
    private String token;

    private QueryReader(String text) {
        this.text = text;
        next();
    }

    public static List<Field> read(String text) {
        QueryReader reader = new QueryReader(text);
        List<Field> fields = reader.fields();
        if (!reader.token.isEmpty()) {
            throw reader.expected("the end");
        }
        return fields;
    }

    /** Returns the piece that was next and goes on. */
    private String next() {
        String before = token;
        Matcher space = SPACE.matcher(text).region(position, text.length());
        if (space.lookingAt()) {
            line += (int) space.group().chars().filter(c -> c == '\n').count();
            position = space.end();
        }
        if (position == text.length()) {
            token = "";
            return before;
        }
        Matcher match = TOKEN.matcher(text).region(position, text.length());
        if (!match.lookingAt()) {
            throw new QueryError(line, "cannot read " + text.charAt(position));
        }
        token = match.group();
        position = match.end();
        return before;
    }

    private QueryError expected(String what) {
        return new QueryError(line, "expected " + what + " but got " + (token.isEmpty() ? "the end" : token));
    }

    private void take(String wanted) {
        if (!token.equals(wanted)) {
            throw expected(wanted);
        }
        next();
    }

    private String name() {
        if (token.isEmpty() || !Character.isLetter(token.charAt(0)) && token.charAt(0) != '_') {
            throw expected("a name");
        }
        return next();
    }

    private List<Field> fields() {
        take("{");
        List<Field> fields = new ArrayList<>();
        do {
            fields.add(field());
        } while (!token.equals("}"));
        next();
        return fields;
    }

    private Field field() {
        String alias = name();
        String name = alias;
        if (token.equals(":")) {
            next();
            name = name();
        }
        Map<String, Object> arguments = token.equals("(") ? arguments() : Map.of();
        return new Field(alias, name, arguments, token.equals("{") ? fields() : List.of());
    }

    private Map<String, Object> arguments() {
        take("(");
        Map<String, Object> arguments = new LinkedHashMap<>();
        do {
            String name = name();
            if (arguments.containsKey(name)) {
                throw new QueryError(line, "argument " + name + " is there twice");
            }
            take(":");
            arguments.put(name, value());
        } while (!token.equals(")"));
        next();
        return arguments;
    }

    private Object value() {
        switch (token) {
            case "true", "false" -> {
                return Boolean.valueOf(next());
            }
            case "null" -> {
                next();
                return null;
            }
            default -> { }
        }
        if (token.startsWith("\"")) {
            String quoted = next();
            return unescape(quoted.substring(1, quoted.length() - 1));
        }
        if (token.matches("-?[0-9]{1,18}")) {
            return Long.valueOf(next());
        }
        throw expected("a value");
    }

    private static String unescape(String text) {
        StringBuilder result = new StringBuilder();
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (c == '\\') {
                char special = text.charAt(++i);
                c = special == 'n' ? '\n' : special;
            }
            result.append(c);
        }
        return result.toString();
    }
}
