package dojo;

import java.time.Clock;
import java.time.Duration;
import java.util.Set;
import java.util.function.Consumer;

/** Makes one answer from many messages. */
public class Offers {
    public Offers(Duration patience, Clock clock, Consumer<Best> out) {
        // todo
    }

    public void ask(String request, Set<String> shops) {
        throw new UnsupportedOperationException("todo ask");
    }

    public void answer(String request, String shop, long cents) {
        throw new UnsupportedOperationException("todo answer");
    }

    public void tick() {
        throw new UnsupportedOperationException("todo tick");
    }

    public int waiting() {
        throw new UnsupportedOperationException("todo waiting");
    }
}
