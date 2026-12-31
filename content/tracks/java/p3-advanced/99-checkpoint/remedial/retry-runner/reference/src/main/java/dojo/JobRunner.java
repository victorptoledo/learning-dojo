package dojo;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.LongAdder;

/** Runs jobs at the same time and retries the ones that fail. */
public final class JobRunner {
    private final RetryPolicy policy;
    private final Semaphore permits;
    private final LongAdder attempts = new LongAdder();

    public JobRunner(RetryPolicy policy, int atOnce) {
        if (atOnce < 1) {
            throw new IllegalArgumentException("atOnce must be at least 1: " + atOnce);
        }
        this.policy = policy;
        this.permits = new Semaphore(atOnce);
    }

    /** One outcome per job, in order. */
    public <T> List<Outcome<T>> runAll(List<Callable<T>> jobs) throws InterruptedException {
        try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
            List<Future<Outcome<T>>> running = new ArrayList<>();
            for (Callable<T> job : jobs) {
                running.add(executor.submit(() -> run(job)));
            }
            List<Outcome<T>> outcomes = new ArrayList<>();
            for (Future<Outcome<T>> job : running) {
                try {
                    outcomes.add(job.get());
                } catch (ExecutionException e) {
                    throw new IllegalStateException(e.getCause());
                }
            }
            return outcomes;
        }
    }

    private <T> Outcome<T> run(Callable<T> job) throws InterruptedException {
        for (int attempt = 1;; attempt++) {
            Exception failure;
            permits.acquire();
            try {
                attempts.increment();
                return new Outcome.Done<>(job.call(), attempt);
            } catch (Exception e) {
                failure = e;
            } finally {
                permits.release();
            }
            Optional<Duration> delay = policy.delayAfter(attempt);
            if (delay.isEmpty()) {
                return new Outcome.GaveUp<>(failure.getMessage(), attempt);
            }
            Thread.sleep(delay.get()); // without a permit
        }
    }

    /** The attempts so far, over all jobs. */
    public long attempts() {
        return attempts.sum();
    }
}
