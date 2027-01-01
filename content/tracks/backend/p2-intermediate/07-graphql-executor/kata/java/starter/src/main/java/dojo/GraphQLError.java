package dojo;

import java.util.List;

/** An entry of the response's {@code errors}: a message and the response keys leading to it. */
public record GraphQLError(String message, List<String> path) {
    public GraphQLError {
        path = List.copyOf(path);
    }
}
