package dojo;

public record Item(int id, String name, int stock) {
    public Item withStock(int stock) {
        return new Item(id, name, stock);
    }
}
