package dojo;

import java.time.Duration;
import java.util.function.Consumer;
import java.util.function.UnaryOperator;

/** Delivers texts on one worker thread. */
public final class Outbox {
    public Outbox(UnaryOperator<String> style, Consumer<String> delivery, System.Logger logger) {
        throw new UnsupportedOperationException("todo Outbox " + style + delivery + logger);
    }

    /** Hands a text to the worker. False after close. */
    public boolean send(String text) {
        throw new UnsupportedOperationException("todo send " + text);
    }

    /** Stops, and returns how many accepted texts were lost. */
    public int close(Duration grace) throws InterruptedException {
        throw new UnsupportedOperationException("todo close within " + grace);
    }
}
