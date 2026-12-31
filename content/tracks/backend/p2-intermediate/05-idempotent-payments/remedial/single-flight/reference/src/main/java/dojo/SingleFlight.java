package dojo;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;

/** Lets only one caller do the work for a key. The others share the result. */
public class SingleFlight<K, V> {
    private record Flight<V>(Thread pilot, CompletableFuture<V> result) {}

    private final ConcurrentMap<K, Flight<V>> flights = new ConcurrentHashMap<>();
    private final AtomicInteger joined = new AtomicInteger();

    public V run(K key, Supplier<V> work) {
        Flight<V> mine = new Flight<>(Thread.currentThread(), new CompletableFuture<>());
        Flight<V> other = flights.putIfAbsent(key, mine);
        if (other != null) {
            return join(key, other);
        }
        try {
            V value = work.get();
            flights.remove(key, mine);
            mine.result().complete(value);
            return value;
        } catch (RuntimeException | Error e) {
            flights.remove(key, mine);
            mine.result().completeExceptionally(e);
            throw e;
        }
    }

    private V join(K key, Flight<V> flight) {
        if (flight.pilot() == Thread.currentThread()) {
            throw new IllegalStateException("key " + key + " is waiting for itself");
        }
        joined.incrementAndGet();
        try {
            return flight.result().join();
        } catch (CompletionException e) {
            if (e.getCause() instanceof Error error) {
                throw error;
            }
            throw (RuntimeException) e.getCause();
        }
    }

    public int joined() {
        return joined.get();
    }
}
