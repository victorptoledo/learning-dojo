package dojo.outline;

/** Counts over a whole tree, computed with one exhaustive switch. See README.md. */
public record Stats(int words, int images, int sections, int depth) {

    public static Stats of(Node node) {
        throw new UnsupportedOperationException("todo: write Stats.of");
    }
}
