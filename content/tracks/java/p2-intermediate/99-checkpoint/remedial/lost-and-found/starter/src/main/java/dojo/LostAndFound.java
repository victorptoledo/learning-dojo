package dojo;

import java.util.List;
import java.util.Map;

/** The desk where people look for their things. */
public final class LostAndFound {
    private final Catalog<Integer, Item> items = new Catalog<>(Item::id);

    /** Stores a found item under the next id. */
    public Item report(String name, String place) {
        throw new UnsupportedOperationException("todo report " + name + " at " + place + " in " + items);
    }

    /** Gives the item an owner. */
    public Item claim(int id, String owner) {
        throw new UnsupportedOperationException("todo claim " + id + " by " + owner);
    }

    /** Place to the names of the items that nobody has claimed, all sorted. */
    public Map<String, List<String>> waitingByPlace() {
        throw new UnsupportedOperationException("todo waitingByPlace");
    }
}
