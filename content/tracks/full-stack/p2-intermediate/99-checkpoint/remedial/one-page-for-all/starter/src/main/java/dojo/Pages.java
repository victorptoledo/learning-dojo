package dojo;

import java.time.Clock;
import java.time.Duration;

/** Decides when a page is built and who may see it. */
public class Pages {
    public enum Mode {
        STATIC,
        SHARED,
        PERSONAL
    }

    public Pages(Clock clock) {
        // todo
    }

    public void page(String path, Mode mode, Duration fresh, Renderer renderer) {
        throw new UnsupportedOperationException("todo page");
    }

    public Response get(String path, String user) {
        throw new UnsupportedOperationException("todo get");
    }

    public void rebuild(String path) {
        throw new UnsupportedOperationException("todo rebuild");
    }
}
