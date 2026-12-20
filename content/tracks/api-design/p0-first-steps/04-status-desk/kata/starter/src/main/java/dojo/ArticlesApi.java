package dojo;

import java.util.Map;
import java.util.TreeMap;

/** An in-memory articles API that answers with the right status codes; see the README. */
public final class ArticlesApi {
    private record Article(String title, int version) {}

    private final Map<Long, Article> articles = new TreeMap<>();
    private long nextId = 1;

    /** Stores an article directly, as version 1, for tests and seed data. */
    public void seed(long id, String title) {
        articles.put(id, new Article(title, 1));
        nextId = Math.max(nextId, id + 1);
    }

    public Response handle(Request request) {
        throw new UnsupportedOperationException("todo: answer the request");
    }
}
