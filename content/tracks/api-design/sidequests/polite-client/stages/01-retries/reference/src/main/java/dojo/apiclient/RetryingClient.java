package dojo.apiclient;

import java.io.UncheckedIOException;
import java.time.Clock;
import java.time.Duration;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.Optional;
import java.util.Set;
import java.util.random.RandomGenerator;

/** Retries what is safe to retry, as politely as the server asks. See README.md. */
public final class RetryingClient implements Transport {

    public static final int MAX_ATTEMPTS = 4;
    public static final Duration BASE_DELAY = Duration.ofMillis(200);
    public static final Duration MAX_BACKOFF = Duration.ofSeconds(10);
    public static final Duration MAX_RETRY_AFTER = Duration.ofSeconds(60);

    private static final Set<String> IDEMPOTENT = Set.of("GET", "HEAD", "PUT", "DELETE", "OPTIONS");
    private static final Set<Integer> TRANSIENT = Set.of(429, 502, 503, 504);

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
        boolean keyed = request.header("Idempotency-Key").isPresent();
        boolean retryable = keyed || IDEMPOTENT.contains(request.method());
        for (int attempt = 1; ; attempt++) {
            Response response;
            try {
                response = transport.send(request);
            } catch (UncheckedIOException failure) {
                if (!retryable || attempt == MAX_ATTEMPTS) {
                    throw failure;
                }
                sleeper.sleep(backoff(attempt));
                continue;
            }
            boolean again = TRANSIENT.contains(response.status()) || (keyed && response.status() == 409);
            if (!retryable || !again || attempt == MAX_ATTEMPTS) {
                return response;
            }
            Optional<Duration> asked = retryAfter(response);
            if (asked.isPresent() && asked.get().compareTo(MAX_RETRY_AFTER) > 0) {
                return response;
            }
            sleeper.sleep(asked.isPresent() ? asked.get() : backoff(attempt));
        }
    }

    /** Full jitter: anything from zero to the capped exponential delay, in whole milliseconds. */
    private Duration backoff(int attempt) {
        long cap = Math.min(MAX_BACKOFF.toMillis(), BASE_DELAY.toMillis() << (attempt - 1));
        return Duration.ofMillis(random.nextLong(cap + 1));
    }

    private Optional<Duration> retryAfter(Response response) {
        Optional<String> header = response.header("Retry-After").map(String::strip);
        if (header.isEmpty()) {
            return Optional.empty();
        }
        String value = header.get();
        if (value.matches("\\d{1,9}")) {
            return Optional.of(Duration.ofSeconds(Long.parseLong(value)));
        }
        try {
            ZonedDateTime when = ZonedDateTime.parse(value, DateTimeFormatter.RFC_1123_DATE_TIME);
            Duration wait = Duration.between(clock.instant(), when.toInstant());
            return Optional.of(wait.isNegative() ? Duration.ZERO : wait);
        } catch (DateTimeParseException unreadable) {
            return Optional.empty();
        }
    }
}
