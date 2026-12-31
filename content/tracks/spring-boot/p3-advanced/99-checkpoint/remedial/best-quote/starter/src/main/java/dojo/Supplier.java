package dojo;

/** Somebody who sells things, slowly. */
public interface Supplier {
    String name();

    long priceCents(String product) throws Exception;
}
