package dojo;

import org.springframework.context.SmartLifecycle;
import org.springframework.stereotype.Component;

@Component
public class LetterWorker implements SmartLifecycle {
    public LetterWorker(Outbox outbox, Printer printer) {
        // todo
    }

    @Override
    public void start() {
        // todo
    }

    @Override
    public void stop() {
        // todo
    }

    @Override
    public boolean isRunning() {
        return false; // todo
    }

    /** The message of the last letter that failed, or null when the last letter was fine. */
    public String lastError() {
        throw new UnsupportedOperationException("todo lastError");
    }
}
