package dojo;

import java.time.Duration;
import org.springframework.context.SmartLifecycle;
import org.springframework.stereotype.Component;

@Component
public class LetterWorker implements SmartLifecycle {
    private final Outbox outbox;
    private final Printer printer;
    private volatile boolean running;
    private volatile String lastError;
    private Thread thread;

    public LetterWorker(Outbox outbox, Printer printer) {
        this.outbox = outbox;
        this.printer = printer;
    }

    @Override
    public synchronized void start() {
        if (!running) {
            running = true;
            thread = Thread.ofPlatform().name("letter-worker").start(this::work);
        }
    }

    @Override
    public synchronized void stop() {
        running = false;
        if (thread == null) {
            return;
        }
        try {
            thread.join(Duration.ofSeconds(5));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    @Override
    public boolean isRunning() {
        return running;
    }

    /** The message of the last letter that failed, or null when the last letter was fine. */
    public String lastError() {
        return lastError;
    }

    private void work() {
        while (running) {
            try {
                String letter = outbox.poll(100);
                if (letter != null) {
                    printer.print(letter);
                    lastError = null;
                }
            } catch (InterruptedException e) {
                return;
            } catch (RuntimeException e) {
                lastError = e.getMessage();
            }
        }
    }
}
