package dojo;

/** The port: where the rules get their prices. */
@FunctionalInterface
public interface Prices {
    /** Throws UnknownZoneException when there is no such zone. */
    Rate rateOf(String zone);
}
