package dojo;

/** A page in memory. The caller can change the data and must say so. */
public final class Page {
    public final int id;
    public final int[] data;

    public Page(int id, int[] data) {
        this.id = id;
        this.data = data;
    }
}
