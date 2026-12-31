package stamp;

import java.util.concurrent.atomic.AtomicLong;

/** PREFIX-000001, PREFIX-000002 and so on. */
public class CountingStamper implements Stamper {
    private final AtomicLong last = new AtomicLong();
    private final String prefix;

    public CountingStamper(String prefix) {
        this.prefix = prefix;
    }

    @Override
    public String next() {
        return "%s-%06d".formatted(prefix, last.incrementAndGet());
    }
}
