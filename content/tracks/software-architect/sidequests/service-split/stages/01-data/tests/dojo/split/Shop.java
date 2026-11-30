package dojo.split;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** The shop monolith and three candidate splits, shared by every stage's tests. */
final class Shop {

    private Shop() {}

    static final List<Module> MODULES = List.of(
            new Module("catalog", Set.of("products"), Set.of()),
            new Module("inventory", Set.of("stock", "products"), Set.of()),
            new Module("orders", Set.of("orders", "order_lines"), Set.of("products", "customers")),
            new Module("payments", Set.of("payments"), Set.of("orders")),
            new Module("customers", Set.of("customers"), Set.of()),
            new Module("reports", Set.of(), Set.of("orders", "payments", "products", "legacy_rates")));

    static Map<String, String> monolith() {
        Map<String, String> split = new HashMap<>();
        MODULES.forEach(module -> split.put(module.name(), "shop"));
        return split;
    }

    static Map<String, String> byModule() {
        Map<String, String> split = new HashMap<>();
        MODULES.forEach(module -> split.put(module.name(), module.name()));
        return split;
    }

    static Map<String, String> coarse() {
        return Map.of(
                "catalog", "catalog", "inventory", "catalog",
                "orders", "checkout", "payments", "checkout",
                "customers", "customers", "reports", "reports");
    }

    static Split split(Map<String, String> serviceOf) {
        return new Split(MODULES, serviceOf);
    }
}
