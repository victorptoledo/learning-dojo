package dojo;

import java.lang.System.Logger.Level;
import java.time.Duration;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;
import java.util.function.UnaryOperator;

/** Delivers texts on one worker thread. */
public final class Outbox {
    private final UnaryOperator<String> style;
    private final Consumer<String> delivery;
    private final System.Logger logger;
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final AtomicInteger accepted = new AtomicInteger();
    private final AtomicInteger finished = new AtomicInteger(); // delivered or failed
    private volatile boolean interrupting;

    public Outbox(UnaryOperator<String> style, Consumer<String> delivery, System.Logger logger) {
        this.style = style;
        this.delivery = delivery;
        this.logger = logger;
    }

    /** Hands a text to the worker. False after close. */
    public boolean send(String text) {
        try {
            worker.execute(() -> deliver(text));
        } catch (RejectedExecutionException e) {
            return false;
        }
        accepted.incrementAndGet();
        return true;
    }

    private void deliver(String text) {
        logger.log(Level.DEBUG, () -> "sending " + text);
        try {
            delivery.accept(style.apply(text));
        } catch (RuntimeException e) {
            if (interrupting) {
                return; // lost, and close reports it
            }
            logger.log(Level.WARNING, "a text was not delivered", e);
        }
        finished.incrementAndGet();
    }

    /** Stops, and returns how many accepted texts were lost. */
    public int close(Duration grace) throws InterruptedException {
        worker.shutdown();
        if (!worker.awaitTermination(grace.toNanos(), TimeUnit.NANOSECONDS)) {
            interrupting = true;
            worker.shutdownNow();
            worker.awaitTermination(1, TimeUnit.SECONDS);
        }
        return accepted.get() - finished.get();
    }
}
