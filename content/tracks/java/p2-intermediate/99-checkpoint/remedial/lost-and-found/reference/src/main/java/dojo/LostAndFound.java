package dojo;

import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.stream.Collectors;

/** The desk where people look for their things. */
public final class LostAndFound {
    private final Catalog<Integer, Item> items = new Catalog<>(Item::id);
    private int lastId;

    /** Stores a found item under the next id. */
    public Item report(String name, String place) {
        lastId++;
        Item item = new Item(lastId, name, place, null);
        items.add(item);
        return item;
    }

    /** Gives the item an owner. */
    public Item claim(int id, String owner) {
        Item item = items.find(id).orElseThrow(() -> new ClaimException.Unknown(id));
        if (item.owner() != null) {
            throw new ClaimException.AlreadyClaimed(id, item.owner());
        }
        Item claimed = item.claimedBy(owner);
        items.replace(claimed);
        return claimed;
    }

    /** Place to the names of the items that nobody has claimed, all sorted. */
    public Map<String, List<String>> waitingByPlace() {
        return items.where(item -> item.owner() == null).stream()
                .sorted((a, b) -> a.name().compareTo(b.name()))
                .collect(Collectors.groupingBy(Item::place, TreeMap::new,
                        Collectors.mapping(Item::name, Collectors.toList())));
    }
}
