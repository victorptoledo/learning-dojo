package dojo;

/** An amount in cents and a currency: a value class written for Java 11, which has no records. */
public final class Money {

    public Money(long cents, String currency) {
        throw new UnsupportedOperationException("todo: write Money");
    }

    public long cents() {
        throw new UnsupportedOperationException("todo: write cents");
    }

    public String currency() {
        throw new UnsupportedOperationException("todo: write currency");
    }

    public Money plus(Money other) {
        throw new UnsupportedOperationException("todo: write plus");
    }

    // todo: equals, hashCode and toString, as a record would write them
}
