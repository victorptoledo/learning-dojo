package dojo.orders;

import java.util.List;

/** The other services a placed order needs (used in stage 4). Each step can fail with a StepFailed. */
public final class Services {

    private Services() {}

    /** A failed step: retryable failures (a timeout) may succeed if tried again, the others will not. */
    public static final class StepFailed extends RuntimeException {
        private final boolean retryable;

        public StepFailed(String message, boolean retryable) {
            super(message);
            this.retryable = retryable;
        }

        public boolean retryable() {
            return retryable;
        }
    }

    public interface Inventory {
        String reserve(String orderId, List<Line> lines);

        void release(String reservationId);
    }

    public interface Payments {
        String charge(String orderId, Money amount);

        void refund(String chargeId);
    }

    public interface Shipping {
        String ship(String orderId);
    }
}
