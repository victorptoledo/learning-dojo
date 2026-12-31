package dojo;

import java.util.HashMap;
import java.util.Map;

/** Keeps some pages of a disk in memory, with the clock algorithm. */
public class PagePool {
    private static final class Frame {
        Page page;
        int pins;
        boolean used;
        boolean dirty;
    }

    private final Disk disk;
    private final Frame[] frames;
    private final Map<Integer, Frame> byPage = new HashMap<>();
    private int hand;

    public PagePool(Disk disk, int frames) {
        this.disk = disk;
        this.frames = new Frame[frames];
        for (int i = 0; i < frames; i++) {
            this.frames[i] = new Frame();
        }
    }

    public Page pin(int id) {
        Frame frame = byPage.get(id);
        if (frame == null) {
            // While there are empty frames, the pages lie in the frames 0, 1, 2 ... without a gap.
            frame = byPage.size() < frames.length ? frames[byPage.size()] : victim();
            write(frame);
            if (frame.page != null) {
                byPage.remove(frame.page.id);
            }
            frame.page = disk.read(id);
            byPage.put(id, frame);
        }
        frame.used = true;
        frame.pins++;
        return frame.page;
    }

    private Frame victim() {
        // The first round clears the used bits, so the second one finds a victim if there is one.
        for (int step = 0; step < 2 * frames.length; step++) {
            Frame frame = frames[hand];
            boolean found = frame.pins == 0 && !frame.used;
            if (frame.pins == 0) {
                frame.used = false;
            }
            hand = (hand + 1) % frames.length;
            if (found) {
                return frame;
            }
        }
        throw new IllegalStateException("all pages are pinned");
    }

    public void unpin(int id, boolean dirty) {
        Frame frame = byPage.get(id);
        if (frame == null || frame.pins == 0) {
            throw new IllegalStateException("page " + id + " is not pinned");
        }
        frame.pins--;
        frame.dirty |= dirty;
    }

    public void flush() {
        for (Frame frame : frames) {
            write(frame);
        }
    }

    private void write(Frame frame) {
        if (frame.dirty) {
            disk.write(frame.page);
            frame.dirty = false;
        }
    }
}
