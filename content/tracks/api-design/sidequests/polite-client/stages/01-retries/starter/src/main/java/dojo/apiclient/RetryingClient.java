package dojo.apiclient;

import java.time.Clock;
import java.time.Duration;
import java.util.random.RandomGenerator;

/** Retries what is safe to retry, as politely as the server asks. See README.md. */
public final class RetryingClient implements Transport {

    public static final int MAX_ATTEMPTS = 4;
    public static final Duration BASE_DELAY = Duration.ofMillis(200);
    public static final Duration MAX_BACKOFF = Duration.ofSeconds(10);
    public static final Duration MAX_RETRY_AFTER = Duration.ofSeconds(60);

    private final Transport transport;
    private final Clock clock;
    private final Sleeper sleeper;
    private final RandomGenerator random;

    public RetryingClient(Transport transport, Clock clock, Sleeper sleeper, RandomGenerator random) {
        this.transport = transport;
        this.clock = clock;
        this.sleeper = sleeper;
        this.random = random;
    }

    @Override
    public Response send(Request request) {
        throw new UnsupportedOperationException("todo: write send");
    }
}
