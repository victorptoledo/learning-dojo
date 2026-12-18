package dojo.orders;

/** An amount in cents of one currency: a value object. See README.md. */
public record Money(long cents, String currency) {

    public static Money zero(String currency) {
        throw new UnsupportedOperationException("todo: write zero");
    }

    public Money plus(Money other) {
        throw new UnsupportedOperationException("todo: write plus");
    }

    public Money times(int quantity) {
        throw new UnsupportedOperationException("todo: write times");
    }
}
