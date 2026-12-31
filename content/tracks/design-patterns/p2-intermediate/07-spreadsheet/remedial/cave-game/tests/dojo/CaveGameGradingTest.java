package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.reflect.Modifier;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class CaveGameGradingTest {
    static String way(CaveGame game) {
        List<String> names = new ArrayList<>();
        for (Room room : game) {
            names.add(room.name());
        }
        return String.join(" ", names);
    }

    @Test
    void one_object_for_each_name() {
        assertSame(Room.of("hall"), Room.of(new String("hall")));
        assertNotSame(Room.of("hall"), Room.of("tunnel"));
        assertEquals(1, IntStream.range(0, 2000).parallel().mapToObj(i -> Room.of("busy")).map(System::identityHashCode).distinct().count());
    }

    @Test
    void the_way_back_starts_at_the_current_room() {
        var game = new CaveGame(Room.of("a"));
        assertEquals("a", way(game));
        game.enter(Room.of("b"));
        game.enter(Room.of("a"));
        assertEquals("a b a", way(game));
    }

    @Test
    void a_save_never_changes_and_works_many_times() {
        var game = new CaveGame(Room.of("a"));
        game.collect(3);
        var early = game.save();
        game.enter(Room.of("b"));
        var late = game.save();
        for (int i = 0; i < 3; i++) {
            game.restore(early);
            assertEquals("a", way(game));
            game.enter(Room.of("x"));
            game.collect(10);
            assertEquals(13, game.coins());
            game.restore(late);
            assertEquals("b a", way(game));
            assertEquals(3, game.coins());
        }
    }

    @Test
    void a_save_keeps_its_secret() {
        var game = new CaveGame(Room.of("a"));
        var foreign = new CaveGame(Room.of("a")).save();
        assertThrows(IllegalArgumentException.class, () -> game.restore(foreign));
        assertTrue(Arrays.stream(CaveGame.Save.class.getDeclaredConstructors()).allMatch(c -> Modifier.isPrivate(c.getModifiers())));
        assertEquals(0, Arrays.stream(CaveGame.Save.class.getDeclaredMethods()).filter(m -> Modifier.isPublic(m.getModifiers())).count());
        assertTrue(Arrays.stream(CaveGame.Save.class.getDeclaredFields()).allMatch(f -> Modifier.isPrivate(f.getModifiers())));
    }

    @Test
    void a_loop_sees_the_way_from_its_beginning() {
        var game = new CaveGame(Room.of("a"));
        game.enter(Room.of("b"));
        var rooms = game.iterator();
        assertEquals("b", rooms.next().name());
        game.enter(Room.of("c"));
        assertEquals("a", rooms.next().name());
        assertFalse(rooms.hasNext());
        assertThrows(NoSuchElementException.class, rooms::next);
        assertThrows(UnsupportedOperationException.class, () -> game.iterator().remove());
        assertEquals("c b a", way(game));
    }

    @Test
    void a_save_on_every_step_of_a_long_way() {
        assertTimeoutPreemptively(Duration.ofSeconds(8), () -> {
            var game = new CaveGame(Room.of("a"));
            List<CaveGame.Save> saves = new ArrayList<>();
            for (int i = 0; i < 200_000; i++) {
                game.enter(Room.of("tunnel"));
                saves.add(game.save());
            }
            game.restore(saves.getFirst());
            assertEquals("tunnel a", way(game));
        });
    }
}
