package dojo;

/** Why an item cannot be claimed. */
public abstract sealed class ClaimException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private ClaimException(String message) {
        super(message);
    }

    public static final class Unknown extends ClaimException {
        private static final long serialVersionUID = 1L;

        public Unknown(int id) {
            super("there is no item " + id);
        }
    }

    public static final class AlreadyClaimed extends ClaimException {
        private static final long serialVersionUID = 1L;

        public AlreadyClaimed(int id, String owner) {
            super("item " + id + " belongs to " + owner);
        }
    }
}
