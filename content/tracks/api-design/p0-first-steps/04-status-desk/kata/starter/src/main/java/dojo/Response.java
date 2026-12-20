package dojo;

import java.util.Map;

/** Status, headers and body ("" when there is none). */
public record Response(int status, Map<String, String> headers, String body) {
    public Response {
        headers = Map.copyOf(headers);
    }

    public static Response of(int status) {
        return new Response(status, Map.of(), "");
    }
}
