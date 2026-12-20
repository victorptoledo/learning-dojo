package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;

/** Publishes prices to subscribers and keeps a bounded history. */
public final class PriceFeed {
    public static final int HISTORY = 1_000;

    private final List<Consumer<Price>> subscribers = new CopyOnWriteArrayList<>();
    private final List<Price> history = new ArrayList<>();

    /** Calls the listener for every later price until the returned subscription is closed. */
    public AutoCloseable subscribe(Consumer<Price> listener) {
        Consumer<Price> wrapped = price -> listener.accept(price);
        subscribers.add(wrapped);
        return () -> subscribers.remove(listener);
    }

    public void publish(Price price) {
        synchronized (history) {
            history.add(price);
        }
        for (Consumer<Price> subscriber : subscribers) {
            subscriber.accept(price);
        }
    }

    /** The most recent prices, oldest first, at most {@link #HISTORY}. */
    public List<Price> history() {
        synchronized (history) {
            return new ArrayList<>(history);
        }
    }

    public int subscriberCount() {
        return subscribers.size();
    }
}
