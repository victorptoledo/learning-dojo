package dojo;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorCompletionService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

/** Asks several friends the same question at once. */
public final class Friends {
    private Friends() {}

    /** The first answer, or why there is none. */
    public static <T> Answer<T> ask(List<Callable<T>> friends, Duration limit) throws InterruptedException {
        long deadline = System.nanoTime() + limit.toNanos();
        try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
            try {
                var finished = new ExecutorCompletionService<T>(executor);
                List<Future<T>> calls = new ArrayList<>();
                for (Callable<T> friend : friends) {
                    calls.add(finished.submit(friend));
                }
                for (int i = 0; i < calls.size(); i++) {
                    Future<T> next = finished.poll(deadline - System.nanoTime(), TimeUnit.NANOSECONDS);
                    if (next == null) {
                        return new Answer.TooLate<>();
                    }
                    if (next.state() == Future.State.SUCCESS) {
                        return new Answer.Found<>(next.resultNow());
                    }
                }
                return new Answer.NobodyKnew<>(calls.stream().map(call -> call.exceptionNow().getMessage()).toList());
            } finally {
                executor.shutdownNow(); // interrupts whoever is still thinking, before close() waits
            }
        }
    }

    /** The answer as a sentence. */
    public static String sentence(Answer<?> answer) {
        return switch (answer) {
            case Answer.Found<?>(var value) -> "The answer is " + value;
            case Answer.NobodyKnew<?>(var reasons) -> "Nobody knew: " + String.join(", ", reasons);
            case Answer.TooLate<?>() -> "Too late";
        };
    }
}
