package dojo;

/** Given: the price to pay with a coupon code. */
public interface Checkout {
    long pay(long cents, String code);
}
