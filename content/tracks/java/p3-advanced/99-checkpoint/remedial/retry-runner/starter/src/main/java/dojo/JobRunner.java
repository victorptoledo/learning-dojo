package dojo;

import java.util.List;
import java.util.concurrent.Callable;

/** Runs jobs at the same time and retries the ones that fail. */
public final class JobRunner {
    public JobRunner(RetryPolicy policy, int atOnce) {
        throw new UnsupportedOperationException("todo JobRunner with " + policy + " and " + atOnce);
    }

    /** One outcome per job, in order. */
    public <T> List<Outcome<T>> runAll(List<Callable<T>> jobs) throws InterruptedException {
        throw new UnsupportedOperationException("todo run " + jobs.size() + " jobs");
    }

    /** The attempts so far, over all jobs. */
    public long attempts() {
        throw new UnsupportedOperationException("todo attempts");
    }
}
