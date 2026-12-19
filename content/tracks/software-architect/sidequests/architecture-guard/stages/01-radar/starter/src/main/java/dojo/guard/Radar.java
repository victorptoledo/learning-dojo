package dojo.guard;

import java.util.List;
import java.util.Set;

/** A technology radar, edition after edition, and the check of what projects use against it. See README.md. */
public final class Radar {

    public enum Ring { ADOPT, TRIAL, ASSESS, HOLD }

    public record Blip(String name, String quadrant, Ring ring, String reason) {}

    public record Usage(String project, String technology) {}

    public void publish(String edition, List<Blip> blips) {
        throw new UnsupportedOperationException("todo: write publish");
    }

    public Ring ring(String technology) {
        throw new UnsupportedOperationException("todo: write ring");
    }

    public List<String> movements() {
        throw new UnsupportedOperationException("todo: write movements");
    }

    public List<String> check(List<Usage> usages, Set<String> exceptions) {
        throw new UnsupportedOperationException("todo: write check");
    }
}
