package dojo.deps;

/**
 * Robert C. Martin's metrics of one module: afferent (Ca) and efferent (Ce) couplings,
 * instability I = Ce / (Ca + Ce), abstractness A and the distance D = |A + I - 1| from the
 * main sequence. The three ratios are rounded to 3 decimals.
 */
public record ModuleMetrics(String name, int afferent, int efferent, double instability, double abstractness,
        double distance) {
}
