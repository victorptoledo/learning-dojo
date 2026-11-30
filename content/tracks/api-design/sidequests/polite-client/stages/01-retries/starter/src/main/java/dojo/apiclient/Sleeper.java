package dojo.apiclient;

import java.time.Duration;

/** Waits. The tests record the waits instead of waiting. */
@FunctionalInterface
public interface Sleeper {
    void sleep(Duration duration);
}
