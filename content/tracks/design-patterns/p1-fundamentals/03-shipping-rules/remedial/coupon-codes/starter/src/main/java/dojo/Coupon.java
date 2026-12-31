package dojo;

/** Turns a price into the price with the coupon. */
@FunctionalInterface
public interface Coupon {
    long apply(long cents);
}
