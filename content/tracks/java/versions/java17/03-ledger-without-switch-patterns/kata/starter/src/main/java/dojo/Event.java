package dojo;

/** Something that happened to an account. Amounts are in cents and always positive. */
public sealed interface Event permits Event.Deposit, Event.Withdrawal, Event.Transfer {

    record Deposit(String account, long cents) implements Event {
        public Deposit {
            Event.requirePositive(cents);
        }
    }

    record Withdrawal(String account, long cents) implements Event {
        public Withdrawal {
            Event.requirePositive(cents);
        }
    }

    record Transfer(String from, String to, long cents) implements Event {
        public Transfer {
            Event.requirePositive(cents);
        }
    }

    private static void requirePositive(long cents) {
        if (cents <= 0) {
            throw new IllegalArgumentException("cents must be positive, was " + cents);
        }
    }
}
