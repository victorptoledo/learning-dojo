package dojo;

import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.Optional;

/** A queue that gives a job again when nobody finishes it. */
public class JobQueue {
    public JobQueue(Duration hidden, int tries, Clock clock) {
        // todo
    }

    public void send(String body) {
        throw new UnsupportedOperationException("todo send");
    }

    public Optional<Job> receive() {
        throw new UnsupportedOperationException("todo receive");
    }

    public boolean done(String receipt) {
        throw new UnsupportedOperationException("todo done");
    }

    public boolean extend(String receipt, Duration more) {
        throw new UnsupportedOperationException("todo extend");
    }

    public boolean giveUp(String receipt) {
        throw new UnsupportedOperationException("todo giveUp");
    }

    public List<String> dead() {
        throw new UnsupportedOperationException("todo dead");
    }
}
