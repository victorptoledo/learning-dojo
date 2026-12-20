package dojo.library;

/** A title the library holds, identified by its ISBN, with the copies on the shelf. */
public final class Book {

    private final String isbn;
    private final String title;
    private int available;

    public Book(String isbn, String title, int available) {
        if (available < 0) {
            throw new IllegalArgumentException("available copies cannot be negative");
        }
        this.isbn = isbn;
        this.title = title;
        this.available = available;
    }

    public String isbn() {
        return isbn;
    }

    public String title() {
        return title;
    }

    public int available() {
        return available;
    }

    public void lend() {
        if (available == 0) {
            throw new IllegalStateException("no copy of " + isbn + " on the shelf");
        }
        available--;
    }

    public void giveBack() {
        available++;
    }
}
