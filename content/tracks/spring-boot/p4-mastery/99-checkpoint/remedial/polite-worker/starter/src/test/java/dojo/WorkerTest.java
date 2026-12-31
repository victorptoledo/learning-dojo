package dojo;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class WorkerTest {
    @Test
    void it_knows_if_it_is_running() {
        LetterWorker worker = new LetterWorker(new Outbox(), new Printer());
        worker.start();
        assertTrue(worker.isRunning());
        worker.stop();
        assertFalse(worker.isRunning());
    }
}
