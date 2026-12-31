package dojo;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.Callable;

/** Asks several friends the same question at once. */
public final class Friends {
    private Friends() {}

    /** The first answer, or why there is none. */
    public static <T> Answer<T> ask(List<Callable<T>> friends, Duration limit) throws InterruptedException {
        throw new UnsupportedOperationException("todo ask " + friends.size() + " friends for " + limit);
    }

    /** The answer as a sentence. */
    public static String sentence(Answer<?> answer) {
        throw new UnsupportedOperationException("todo sentence for " + answer);
    }
}
