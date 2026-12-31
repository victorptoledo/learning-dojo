package dojo;

/**
 * A request to the articles API. {@code token} is the bearer token or null, {@code body} the
 * article's title for POST, PUT and PATCH, {@code ifMatch} the If-Match header or null.
 */
public record Request(Method method, String path, String token, String body, String ifMatch) {
    public static Request of(Method method, String path, String token) {
        return new Request(method, path, token, null, null);
    }

    public Request withBody(String body) {
        return new Request(method, path, token, body, ifMatch);
    }

    public Request ifMatch(String etag) {
        return new Request(method, path, token, body, etag);
    }
}
