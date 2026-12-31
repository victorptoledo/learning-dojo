package dojo;

import java.util.Iterator;
import java.util.NoSuchElementException;

/** The way through a cave, with saves. */
public class CaveGame implements Iterable<Room> {
    private record Step(Room room, Step before) {}

    /** A picture of a game. Only the game can look into it. */
    public static final class Save {
        private final CaveGame game;
        private final Step last;
        private final int coins;

        private Save(CaveGame game, Step last, int coins) {
            this.game = game;
            this.last = last;
            this.coins = coins;
        }
    }

    private Step last;
    private int coins;

    public CaveGame(Room start) {
        last = new Step(start, null);
    }

    public void enter(Room room) {
        last = new Step(room, last);
    }

    public void collect(int coins) {
        this.coins += coins;
    }

    public int coins() {
        return coins;
    }

    public Save save() {
        return new Save(this, last, coins);
    }

    public void restore(Save save) {
        if (save.game != this) {
            throw new IllegalArgumentException("a save of another game");
        }
        last = save.last;
        coins = save.coins;
    }

    /** From the current room back to the start. */
    @Override
    public Iterator<Room> iterator() {
        return new Iterator<>() {
            private Step at = last;

            @Override
            public boolean hasNext() {
                return at != null;
            }

            @Override
            public Room next() {
                if (at == null) {
                    throw new NoSuchElementException();
                }
                Room room = at.room();
                at = at.before();
                return room;
            }
        };
    }
}
