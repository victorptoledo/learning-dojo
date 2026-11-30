package dojo.cache;

import java.util.List;
import java.util.Map;

/** A store that can load many products in one round trip (`where id in (...)`). */
public interface BulkProductStore extends ProductStore {

    /** The products found among the ids, by id; ids with no product are left out. */
    Map<String, Product> loadAll(List<String> ids);
}
