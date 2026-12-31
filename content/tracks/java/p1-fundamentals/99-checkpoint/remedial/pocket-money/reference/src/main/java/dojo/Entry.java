package dojo;

/** One change in the wallet, in cents. */
public sealed interface Entry {
    record Earned(String from, long cents) implements Entry {
        public Earned {
            from = clean(from);
            positive(cents);
        }
    }

    record Spent(String category, long cents) implements Entry {
        public Spent {
            category = clean(category);
            positive(cents);
        }
    }

    /** Into the piggy bank. */
    record Moved(long cents) implements Entry {
        public Moved {
            positive(cents);
        }
    }

    private static String clean(String text) {
        if (text == null || text.isBlank()) {
            throw new IllegalArgumentException("the text must not be blank");
        }
        return text.strip();
    }

    private static void positive(long cents) {
        if (cents <= 0) {
            throw new IllegalArgumentException("cents must be positive, not " + cents);
        }
    }
}
