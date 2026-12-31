package dojo;

import java.util.Iterator;

/** The way through a cave, with saves. */
public class CaveGame implements Iterable<Room> {
    /** A picture of a game. Only the game can look into it. */
    public static final class Save {
        private Save() {}
    }

    public CaveGame(Room start) {
        // todo
    }

    public void enter(Room room) {
        throw new UnsupportedOperationException("todo enter");
    }

    public void collect(int coins) {
        throw new UnsupportedOperationException("todo collect");
    }

    public int coins() {
        throw new UnsupportedOperationException("todo coins");
    }

    public Save save() {
        throw new UnsupportedOperationException("todo save");
    }

    public void restore(Save save) {
        throw new UnsupportedOperationException("todo restore");
    }

    /** From the current room back to the start. */
    @Override
    public Iterator<Room> iterator() {
        throw new UnsupportedOperationException("todo iterator");
    }
}
