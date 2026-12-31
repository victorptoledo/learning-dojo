package dojo;

/** Keeps some pages of a disk in memory, with the clock algorithm. */
public class PagePool {
    public PagePool(Disk disk, int frames) {
        // todo
    }

    public Page pin(int id) {
        throw new UnsupportedOperationException("todo pin");
    }

    public void unpin(int id, boolean dirty) {
        throw new UnsupportedOperationException("todo unpin");
    }

    public void flush() {
        throw new UnsupportedOperationException("todo flush");
    }
}
