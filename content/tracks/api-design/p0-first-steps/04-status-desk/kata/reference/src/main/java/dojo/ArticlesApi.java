package dojo;

import java.util.Map;
import java.util.TreeMap;
import java.util.stream.Collectors;

/** An in-memory articles API that answers with the right status codes; see the README. */
public final class ArticlesApi {
    private record Article(String title, int version) {
        String etag() {
            return "\"v" + version + "\"";
        }
    }

    private static final String COLLECTION_ALLOW = "GET, HEAD, POST, OPTIONS";
    private static final String ITEM_ALLOW = "GET, HEAD, PUT, PATCH, DELETE, OPTIONS";

    private final Map<Long, Article> articles = new TreeMap<>();
    private long nextId = 1;

    /** Stores an article directly, as version 1, for tests and seed data. */
    public void seed(long id, String title) {
        articles.put(id, new Article(title, 1));
        nextId = Math.max(nextId, id + 1);
    }

    public Response handle(Request request) {
        var path = request.path();
        Long id = null;
        boolean collection = path.equals("/articles");
        if (!collection) {
            if (!path.matches("/articles/[1-9][0-9]{0,17}")) {
                return Response.of(404);
            }
            id = Long.parseLong(path.substring("/articles/".length()));
        }
        var token = request.token();
        if (!"reader".equals(token) && !"writer".equals(token)) {
            return new Response(401, Map.of("WWW-Authenticate", "Bearer"), "");
        }
        var method = request.method();
        var allow = collection ? COLLECTION_ALLOW : ITEM_ALLOW;
        if (!allow.contains(method.name())) {
            return new Response(405, Map.of("Allow", allow), "");
        }
        if (method == Method.OPTIONS) {
            return new Response(204, Map.of("Allow", allow), "");
        }
        if (!Methods.isSafe(method) && !"writer".equals(token)) {
            return Response.of(403);
        }
        return collection ? collectionRequest(request) : itemRequest(request, id);
    }

    private Response collectionRequest(Request request) {
        if (request.method() == Method.POST) {
            var invalid = validate(request.body());
            if (invalid != null) {
                return invalid;
            }
            if (titleTaken(request.body(), null)) {
                return Response.of(409);
            }
            long id = nextId++;
            var article = new Article(request.body().strip(), 1);
            articles.put(id, article);
            return new Response(201, Map.of("Location", "/articles/" + id, "ETag", article.etag()), article.title());
        }
        var body = articles.keySet().stream().map(String::valueOf).collect(Collectors.joining(","));
        return new Response(200, Map.of(), request.method() == Method.HEAD ? "" : body);
    }

    private Response itemRequest(Request request, long id) {
        var article = articles.get(id);
        var method = request.method();
        if (article == null && method != Method.PUT) {
            return Response.of(404);
        }
        if (request.ifMatch() != null && (article == null || !request.ifMatch().equals(article.etag()))) {
            return Response.of(412);
        }
        switch (method) {
            case GET, HEAD -> {
                return new Response(200, Map.of("ETag", article.etag()), method == Method.GET ? article.title() : "");
            }
            case DELETE -> {
                articles.remove(id);
                return Response.of(204);
            }
            default -> {
                var invalid = validate(request.body());
                if (invalid != null) {
                    return invalid;
                }
                if (titleTaken(request.body(), id)) {
                    return Response.of(409);
                }
                var updated = new Article(request.body().strip(), article == null ? 1 : article.version() + 1);
                articles.put(id, updated);
                nextId = Math.max(nextId, id + 1);
                if (article == null) {
                    return new Response(201, Map.of("Location", "/articles/" + id, "ETag", updated.etag()),
                            updated.title());
                }
                return new Response(200, Map.of("ETag", updated.etag()), updated.title());
            }
        }
    }

    private static Response validate(String title) {
        if (title == null || title.isBlank() || title.strip().length() > 80) {
            return Response.of(422);
        }
        return null;
    }

    private boolean titleTaken(String title, Long except) {
        return articles.entrySet().stream()
                .anyMatch(e -> !e.getKey().equals(except) && e.getValue().title().equalsIgnoreCase(title.strip()));
    }
}
