package dojo;

import java.util.function.LongUnaryOperator;

/** Who is on the bus, and what this kind of person pays. */
public enum Passenger {
    ADULT(cents -> cents),
    CHILD(cents -> cents / 2),
    STUDENT(cents -> cents - cents * 25 / 100),
    SENIOR(cents -> Math.min(cents - cents * 40 / 100, 400));

    private final LongUnaryOperator price;

    Passenger(LongUnaryOperator price) {
        this.price = price;
    }

    /** The price for this kind of person. */
    public long discount(long cents) {
        return price.applyAsLong(cents);
    }
}
