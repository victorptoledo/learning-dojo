package dojo;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Loads the parts of a page in the time that is left. */
public class Page {
    private static final int PATIENCE = 3;

    public static Map<String, String> load(Budget budget, List<Part> parts) {
        Map<String, String> loaded = new LinkedHashMap<>();
        for (Part part : parts) {
            if (part.required()) {
                if (budget.left().isZero()) {
                    throw new TooLate(part.name());
                }
                loaded.put(part.name(), load(budget, part));
            } else if (budget.left().isPositive() && budget.left().compareTo(part.usual()) >= 0) {
                try {
                    loaded.put(part.name(), load(budget, part));
                } catch (RuntimeException e) {
                    // The page is still useful without this part.
                }
            }
        }
        return loaded;
    }

    private static String load(Budget budget, Part part) {
        return part.loader().apply(budget.timeout(part.usual().multipliedBy(PATIENCE)));
    }
}
