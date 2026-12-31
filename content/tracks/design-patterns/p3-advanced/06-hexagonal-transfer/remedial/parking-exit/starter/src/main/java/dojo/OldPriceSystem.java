package dojo;

/** The old system. It takes and gives texts. */
@FunctionalInterface
public interface OldPriceSystem {
    String query(String request);
}
