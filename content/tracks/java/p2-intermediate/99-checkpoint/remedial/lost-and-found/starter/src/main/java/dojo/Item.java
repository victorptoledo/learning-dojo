package dojo;

/** Something that was found. The owner is null until somebody claims it. */
public record Item(int id, String name, String place, String owner) {
    /** The same item with an owner. */
    public Item claimedBy(String newOwner) {
        return new Item(id, name, place, newOwner);
    }
}
