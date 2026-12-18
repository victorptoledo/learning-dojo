package dojo;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;

/** Publishes prices to subscribers and keeps a bounded history. */
public final class PriceFeed {
    public static final int HISTORY = 1_000;

    private final List<Consumer<Price>> subscribers = new CopyOnWriteArrayList<>();
    private final ArrayDeque<Price> history = new ArrayDeque<>();

    /** Calls the listener for every later price until the returned subscription is closed. */
    public AutoCloseable subscribe(Consumer<Price> listener) {
        Consumer<Price> subscription = listener::accept;   // a distinct object per subscription
        subscribers.add(subscription);
        return () -> subscribers.remove(subscription);
    }

    public void publish(Price price) {
        synchronized (history) {
            if (history.size() == HISTORY) {
                history.removeFirst();
            }
            history.addLast(price);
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
