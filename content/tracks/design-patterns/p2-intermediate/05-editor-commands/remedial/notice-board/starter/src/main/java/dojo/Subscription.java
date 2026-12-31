package dojo;

/** The way out of a subscription. */
@FunctionalInterface
public interface Subscription {
    void cancel();
}
