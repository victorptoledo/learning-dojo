package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.Map;

/** Decides when a page is built and who may see it. */
public class Pages {
    private static final Duration A_YEAR = Duration.ofDays(365);

    public enum Mode {
        STATIC,
        SHARED,
        PERSONAL
    }

    private record Page(Mode mode, Duration fresh, Renderer renderer) {
        String cacheControl() {
            return "public, max-age=0, s-maxage=" + (mode == Mode.STATIC ? A_YEAR : fresh).toSeconds();
        }
    }

    private record Kept(String html, Instant until) {}

    private final Clock clock;
    private final Map<String, Page> pages = new HashMap<>();
    private final Map<String, Kept> kept = new HashMap<>();

    public Pages(Clock clock) {
        this.clock = clock;
    }

    public synchronized void page(String path, Mode mode, Duration fresh, Renderer renderer) {
        pages.put(path, new Page(mode, fresh, renderer));
    }

    public synchronized Response get(String path, String user) {
        Page page = pages.get(path);
        if (page == null) {
            return nothing(404, "no-store");
        }
        return page.mode() == Mode.PERSONAL ? personal(page, user) : shared(path, page);
    }

    private static Response nothing(int status, String cacheControl) {
        return new Response(status, "", cacheControl);
    }

    private static Response personal(Page page, String user) {
        if (user == null) {
            return nothing(401, "private, no-store");
        }
        try {
            return new Response(200, page.renderer().render(user), "private, no-store");
        } catch (RuntimeException e) {
            return nothing(500, "no-store");
        }
    }

    private Response shared(String path, Page page) {
        Kept old = kept.get(path);
        if (old != null && clock.instant().isBefore(old.until())) {
            return new Response(200, old.html(), page.cacheControl());
        }
        try {
            String html = page.renderer().render(null);
            Instant until = page.mode() == Mode.STATIC ? Instant.MAX : clock.instant().plus(page.fresh());
            kept.put(path, new Kept(html, until));
            return new Response(200, html, page.cacheControl());
        } catch (RuntimeException e) {
            return old == null ? nothing(500, "no-store") : new Response(200, old.html(), "no-store");
        }
    }

    public synchronized void rebuild(String path) {
        kept.remove(path);
    }
}
