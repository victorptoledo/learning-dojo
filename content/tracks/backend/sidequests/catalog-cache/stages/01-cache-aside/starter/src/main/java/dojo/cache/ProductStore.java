package dojo.cache;

import java.util.Optional;

/** The database behind the cache: slow, so every call that reaches it counts. */
public interface ProductStore {

    /** The product, or empty when there is none with that id. */
    Optional<Product> load(String id);

    /** Inserts or replaces the product. */
    void save(Product product);
}
