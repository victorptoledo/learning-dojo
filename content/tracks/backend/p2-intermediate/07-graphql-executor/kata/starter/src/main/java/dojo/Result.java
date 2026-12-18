package dojo;

import java.util.List;
import java.util.Map;

/** A GraphQL response: {@code data} (null when the query is invalid) and {@code errors}. */
public record Result(Map<String, Object> data, List<GraphQLError> errors) {
    public Result {
        errors = List.copyOf(errors);
    }
}
