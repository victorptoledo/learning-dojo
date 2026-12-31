package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

import org.junit.jupiter.api.Test;

class CaveGameTest {
    @Test
    void back_to_the_save() {
        var game = new CaveGame(Room.of("entrance"));
        game.collect(5);
        CaveGame.Save save = game.save();
        game.enter(Room.of("dragon"));
        game.collect(-5);
        game.restore(save);
        assertEquals(5, game.coins());
        assertSame(Room.of("entrance"), game.iterator().next());
    }
}
