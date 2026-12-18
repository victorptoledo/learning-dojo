package dojo.orders;

/** An amount in cents of one currency: a value object. See README.md. */
public record Money(long cents, String currency) {

    public Money {
        if (currency == null || !currency.matches("[A-Z]{3}")) {
            throw new IllegalArgumentException("currency must be three capital letters: " + currency);
        }
        if (cents < 0) {
            throw new IllegalArgumentException("money cannot be negative");
        }
    }

    public static Money zero(String currency) {
        return new Money(0, currency);
    }

    public Money plus(Money other) {
        if (!currency.equals(other.currency)) {
            throw new IllegalArgumentException("cannot add " + other.currency + " to " + currency);
        }
        return new Money(Math.addExact(cents, other.cents), currency);
    }

    public Money times(int quantity) {
        if (quantity < 0) {
            throw new IllegalArgumentException("quantity cannot be negative");
        }
        return new Money(Math.multiplyExact(cents, quantity), currency);
    }
}
