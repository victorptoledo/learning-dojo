package dojo;

/** The shape of the cache, and how many instructions a program may run. */
public record Config(int cacheLines, int lineWords, int maxSteps) {
    public static final Config DEFAULT = new Config(4, 4, 100_000);
}
