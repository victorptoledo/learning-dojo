package dojo;

import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * Naive: the rules are strategies now, but the calculator still finds one by comparing
 * names in a loop, a branch per method in disguise. The structure tests must catch it.
 */
public class ShippingCalculator {
    private final Map<String, ShippingRule> rules;

    public ShippingCalculator() {
        this(ShippingRules.builtIn());
    }

    public ShippingCalculator(Map<String, ShippingRule> rules) {
        this.rules = Map.copyOf(rules);
    }

    public long quoteCents(String method, Parcel parcel) {
        for (Map.Entry<String, ShippingRule> entry : rules.entrySet()) {
            if (entry.getKey().equals(method)) {
                return entry.getValue().quoteCents(parcel);
            }
        }
        throw new IllegalArgumentException("unknown shipping method: " + method);
    }

    public Set<String> methods() {
        return new TreeSet<>(rules.keySet());
    }

    public ShippingCalculator with(String method, ShippingRule rule) {
        Map<String, ShippingRule> more = new HashMap<>(rules);
        more.put(method, rule);
        return new ShippingCalculator(more);
    }

    public String cheapest(Parcel parcel) {
        String best = null;
        long bestPrice = Long.MAX_VALUE;
        for (String method : methods()) {
            try {
                long price = quoteCents(method, parcel);
                if (price < bestPrice) {
                    best = method;
                    bestPrice = price;
                }
            } catch (IllegalArgumentException refused) {
                // this method cannot ship the parcel
            }
        }
        if (best == null) {
            throw new IllegalArgumentException("no method can ship this parcel");
        }
        return best;
    }
}
