package dojo;

import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import org.springframework.stereotype.Component;

/** The letters that wait. */
@Component
public class Outbox {
    private final BlockingQueue<String> letters = new LinkedBlockingQueue<>();

    public void add(String letter) {
        letters.add(letter);
    }

    /** The next letter, or null when none came in time. */
    public String poll(long millis) throws InterruptedException {
        return letters.poll(millis, TimeUnit.MILLISECONDS);
    }

    public int size() {
        return letters.size();
    }
}
