package dojo.lifecycle;

import java.util.Map;

/** An HTTP response. */
public record Response(int status, Map<String, String> headers, String body) {

    public Response {
        headers = Map.copyOf(headers);
    }
}
