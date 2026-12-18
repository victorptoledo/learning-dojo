package dojo.lifecycle;

import java.util.List;

/** One operation of an API description: method, path template, request parameters and response fields. */
public record Operation(String method, String path, List<Field> params, List<Field> response) {

    public Operation {
        params = List.copyOf(params);
        response = List.copyOf(response);
    }

    public String key() {
        return method + " " + path;
    }
}
